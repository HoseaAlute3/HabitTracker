#!/usr/bin/env python3
"""
Simple terminal habit tracker with streaks and ASCII badges.
I wrote this to keep my dev life honest — small, useful, and easy to fork.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime, date, timedelta
from typing import Dict, Optional, List

DATA_FILE = "habits.json"
DATE_FMT = "%Y-%m-%d"

# Badges thresholds in days -> ASCII badge or short name
BADGES = {
    3: "[Bronze ★",
    7: "[Silver ★★",
    14: "[Gold ★★★",
    30: "[Legendary ★★★★",
}


@dataclass
class Habit:
    name: str
    target_per_day: int = 1  # not heavily used now, reserved for future
    created_at: str = date.today().strftime(DATE_FMT)
    last_done: Optional[str] = None
    streak: int = 0
    best_streak: int = 0

    def touch(self, when: date | None = None) -> None:
        """Mark habit as done today (or on `when`).
        I prefer short functions; this one updates streak & last_done.
        """
        when = when or date.today()
        today_s = when.strftime(DATE_FMT)

        if self.last_done is None:
            # first time doing it
            self.streak = 1
        else:
            last = datetime.strptime(self.last_done, DATE_FMT).date()
            if last == when:
                # already marked today — keep as is
                return
            if last + timedelta(days=1) == when:
                # consecutive day
                self.streak += 1
            else:
                # broke the streak
                self.streak = 1

        self.last_done = today_s
        if self.streak > self.best_streak:
            self.best_streak = self.streak

    def as_dict(self) -> Dict:
        return asdict(self)

    def badge(self) -> Optional[str]:
        # return highest badge earned for current streak
        earned = [v for k, v in sorted(BADGES.items()) if self.streak >= k]
        return earned[-1] + "]" if earned else None


class HabitStore:
    def __init__(self, path: str = DATA_FILE) -> None:
        self.path = path
        self.habits: Dict[str, Habit] = {}
        self._load()

    def _load(self) -> None:
        if not os.path.exists(self.path):
            self._save()  # create empty file
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            raw = {}

        for name, data in raw.items():
            self.habits[name] = Habit(**data)

    def _save(self) -> None:
        dump = {name: h.as_dict() for name, h in self.habits.items()}
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(dump, f, indent=2)

    def add(self, name: str, target_per_day: int = 1) -> Habit:
        if name in self.habits:
            return self.habits[name]
        h = Habit(name=name, target_per_day=target_per_day)
        self.habits[name] = h
        self._save()
        return h

    def remove(self, name: str) -> bool:
        if name in self.habits:
            del self.habits[name]
            self._save()
            return True
        return False

    def mark_done(self, name: str, when: date | None = None) -> bool:
        when = when or date.today()
        if name not in self.habits:
            return False
        self.habits[name].touch(when)
        self._save()
        return True

    def list(self) -> List[Habit]:
        return list(self.habits.values())


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def print_header() -> None:
    print("\n=== Journey Habit — Track small wins daily ===\n")


def nice_date(d: Optional[str]) -> str:
    return d if d is not None else "never"


def show_habits(store: HabitStore) -> None:
    hs = store.list()
    if not hs:
        print("No habits yet. Add one from the menu.")
        return

    print("{:<30} {:<10} {:<12} {:<10} {:<10}".format("Habit", "Streak", "Best", "Last", "Badge"))
    print("-" * 75)
    for h in hs:
        b = h.badge() or "-"
        print("{:<30} {:<10} {:<12} {:<10} {:<10}".format(h.name[:28], f"{h.streak}d", f"{h.best_streak}d", nice_date(h.last_done), b))


def input_choice(prompt: str, choices: List[str]) -> str:
    c = input(prompt).strip()
    while c not in choices:
        print("Invalid choice — try again.")
        c = input(prompt).strip()
    return c


def add_habit_flow(store: HabitStore) -> None:
    name = input("New habit name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    if name in store.habits:
        print("Habit already exists — I'll not duplicate it.")
        return
    store.add(name)
    print(f"Added habit: {name}")


def remove_habit_flow(store: HabitStore) -> None:
    name = input("Habit name to remove: ").strip()
    if not name:
        return
    ok = store.remove(name)
    if ok:
        print(f"Removed {name}")
    else:
        print("Not found.")


def mark_done_flow(store: HabitStore) -> None:
    name = input("Mark which habit as done: ").strip()
    if not name:
        return
    if name not in store.habits:
        print("Habit not found — check spelling or add it first.")
        return
    store.mark_done(name)
    h = store.habits[name]
    print(f"Nice — {name} marked done. Current streak: {h.streak} days.")
    if h.badge():
        print(f"Badge earned: {h.badge()}")


def quick_today_all(store: HabitStore) -> None:
    # mark all habits done for today
    for name in list(store.habits.keys()):
        store.mark_done(name)
    print("Marked all habits done for today — good job.")


def main_menu() -> None:
    store = HabitStore()

    while True:
        clear_screen()
        print_header()
        show_habits(store)

        print("\nMenu:\n1) Add habit\n2) Remove habit\n3) Mark habit done\n4) Mark all done today\n5) Exit\n")
        choice = input_choice("Choose [1-5]: ", ["1", "2", "3", "4", "5"])

        if choice == "1":
            add_habit_flow(store)
        elif choice == "2":
            remove_habit_flow(store)
        elif choice == "3":
            mark_done_flow(store)
        elif choice == "4":
            quick_today_all(store)
        elif choice == "5":
            print("See you — keep building.")
            break

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main_menu()