import json, re, os
from datetime import datetime, date

FILE = "tasks.json"

def load():
    if not os.path.exists(FILE):
        return []
    with open(FILE) as f:
        return json.load(f)

def save(tasks):
    with open(FILE, "w") as f:
        json.dump(tasks, f, indent=2)

def find_date(text):
    # looks for 20 Dec, 20/12, tomorrow, Friday etc.
    m = re.search(r'(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*)', text, re.I)
    if m: return m.group(1)
    m = re.search(r'(\d{1,2}/\d{1,2}(?:/\d{2,4})?)', text)
    if m: return m.group(1)
    for word in ["tomorrow", "today", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "next week"]:
        if word in text.lower():
            return word
    return "No date"

def find_owner(text):
    # looks for: Boitumelo to..., @Boitumelo, Boitumelo: 
    m = re.search(r'@(\w+)', text)
    if m: return m.group(1)
    m = re.search(r'^([A-Z][a-z]+)\s+to\b', text)
    if m: return m.group(1)
    return "Unassigned"

def parse_note(note):
    tasks = []
    # split by line or bullet
    lines = [l.strip("-•* ") for l in note.split("\n") if l.strip()]
    keywords = ["to do", "need to", "must", "should", "remind", "follow up", "send", "call", "book", "finish", "submit", "prepare"]
    for line in lines:
        if any(k in line.lower() for k in keywords) or len(lines) == 1:
            tasks.append({
                "task": line,
                "owner": find_owner(line),
                "due": find_date(line),
                "done": False,
                "created": str(date.today())
            })
    return tasks

def main():
    while True:
        print("\n--- AI ORGANISER ---")
        print("1. Add a note")
        print("2. View all tasks")
        print("3. Mark task as done")
        print("4. Exit")
        choice = input("Choose: ")

        tasks = load()

        if choice == "1":
            print("\nPaste your messy note (type END on a new line to finish):")
            lines = []
            while True:
                l = input()
                if l.strip().upper() == "END":
                    break
                lines.append(l)
            note = "\n".join(lines)
            new = parse_note(note)
            tasks.extend(new)
            save(tasks)
            print(f"\nFound {len(new)} action items:")
            for t in new:
                print(f"- {t['task']} | Owner: {t['owner']} | Due: {t['due']}")

        elif choice == "2":
            if not tasks:
                print("No tasks yet.")
            for i, t in enumerate(tasks):
                status = "✅ DONE" if t['done'] else "⏳ TODO"
                print(f"{i+1}. [{status}] {t['task']} | {t['owner']} | Due: {t['due']}")

        elif choice == "3":
            num = int(input("Task number to mark done: ")) - 1
            if 0 <= num < len(tasks):
                tasks[num]['done'] = True
                save(tasks)
                print("Marked as done!")

        elif choice == "4":
            break

if __name__ == "__main__":
    main()

