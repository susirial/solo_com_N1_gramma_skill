#!/usr/bin/env python3
"""Lightweight CLI for learner-level N1 grammar progress storage."""

from __future__ import annotations

import argparse
import json
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


VERSION = "1.0.0"
DEFAULT_REVIEW_DAYS = 1
VALID_STATUSES = {"unseen", "learning", "review_due", "mastered", "weak"}
VALID_MODES = {"new_study", "review", "distinction", "query", "unknown"}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def add_days_iso(days: int) -> str:
    return (
        datetime.now(timezone.utc).replace(microsecond=0) + timedelta(days=days)
    ).isoformat().replace("+00:00", "Z")


class ProgressStore:
    def __init__(self) -> None:
        self.repo_root = Path(__file__).resolve().parent.parent
        self.index_path = self.repo_root / "skills" / "n1-grammar-study" / "resources" / "grammar-index.json"
        self.state_root = self.repo_root / "state" / "learners"
        self.index = self._load_index()
        self.index_order = {
            item["grammar_id"]: position
            for position, item in enumerate(self.index["grammar_points"])
        }
        self.grammar_lookup = {
            item["grammar_id"]: item for item in self.index["grammar_points"]
        }

    def _load_index(self) -> dict[str, Any]:
        with self.index_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def learner_file(self, learner_id: str) -> Path:
        return self.state_root / learner_id / "n1-grammar-progress.json"

    def _build_entry(self, grammar_point: dict[str, Any]) -> dict[str, Any]:
        category = grammar_point.get("category", "")
        priority = grammar_point.get("priority", "")
        next_action = "可作为下一轮新学语法。"
        if priority == "high":
            next_action = "优先纳入首轮高价值 N1 语法学习。"
        return {
            "grammar_id": grammar_point["grammar_id"],
            "grammar": grammar_point["grammar"],
            "status": "unseen",
            "first_studied_at": None,
            "last_studied_at": None,
            "review_due_at": None,
            "study_count": 0,
            "mastery_score": 0,
            "confusions": [],
            "last_mode": "unknown",
            "last_summary": None,
            "weak_reason": None,
            "next_action": next_action,
            "tags": [value for value in (category, priority) if value],
        }

    def build_initial_store(self, learner_id: str) -> dict[str, Any]:
        grammar_progress = [
            self._build_entry(grammar_point) for grammar_point in self.index["grammar_points"]
        ]
        store = {
            "version": VERSION,
            "learner_id": learner_id,
            "updated_at": utc_now_iso(),
            "summary": {},
            "grammar_progress": grammar_progress,
        }
        self._refresh_summary(store)
        return store

    def load_or_init(self, learner_id: str) -> tuple[dict[str, Any], Path, bool]:
        target = self.learner_file(learner_id)
        if target.exists():
            with target.open("r", encoding="utf-8") as file:
                store = json.load(file)
            created = False
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            store = self.build_initial_store(learner_id)
            created = True
        return store, target, created

    def save(self, store: dict[str, Any], target: Path) -> None:
        store["updated_at"] = utc_now_iso()
        self._refresh_summary(store)
        self._sort_entries(store)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8") as file:
            json.dump(store, file, ensure_ascii=False, indent=2)
            file.write("\n")

    def _refresh_summary(self, store: dict[str, Any]) -> None:
        summary = {
            "unseen": 0,
            "learning": 0,
            "review_due": 0,
            "mastered": 0,
            "weak": 0,
        }
        for item in store["grammar_progress"]:
            summary[item["status"]] += 1
        store["summary"] = summary

    def _sort_entries(self, store: dict[str, Any]) -> None:
        store["grammar_progress"].sort(
            key=lambda item: self.index_order.get(item["grammar_id"], len(self.index_order))
        )

    def find_entry(self, store: dict[str, Any], grammar_id: str) -> dict[str, Any]:
        for item in store["grammar_progress"]:
            if item["grammar_id"] == grammar_id:
                return item
        raise KeyError(f"未找到 grammar_id: {grammar_id}")

    def ensure_entry(self, store: dict[str, Any], grammar_id: str) -> dict[str, Any]:
        if grammar_id not in self.grammar_lookup:
            raise KeyError(f"grammar_id 不在 grammar-index.json 中: {grammar_id}")
        try:
            return self.find_entry(store, grammar_id)
        except KeyError:
            entry = self._build_entry(self.grammar_lookup[grammar_id])
            store["grammar_progress"].append(entry)
            return entry


def clean_confusions(values: list[str] | None) -> list[str]:
    if not values:
        return []
    cleaned: list[str] = []
    for value in values:
        if not value:
            continue
        for part in value.split(","):
            item = part.strip()
            if item and item not in cleaned:
                cleaned.append(item)
    return cleaned


def merge_confusions(original: list[str], incoming: list[str], replace: bool) -> list[str]:
    if replace:
        return incoming
    merged = list(original)
    for item in incoming:
        if item not in merged:
            merged.append(item)
    return merged


def normalize_status(status: str | None, default: str) -> str:
    value = status or default
    if value not in VALID_STATUSES:
        raise ValueError(f"非法 status: {value}")
    return value


def normalize_mode(mode: str | None, default: str) -> str:
    value = mode or default
    if value not in VALID_MODES:
        raise ValueError(f"非法 mode: {value}")
    return value


def normalize_mastery_score(score: int | None, fallback: int) -> int:
    value = fallback if score is None else score
    if not 0 <= value <= 100:
        raise ValueError(f"mastery_score 必须在 0 到 100 之间: {value}")
    return value


def apply_complete(store: ProgressStore, data: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    entry = store.ensure_entry(data, args.grammar_id)
    now = utc_now_iso()

    incoming_confusions = clean_confusions(args.confusion)
    new_status = normalize_status(args.status, "review_due")
    new_mode = normalize_mode(args.mode, "new_study")

    if entry["first_studied_at"] is None:
        entry["first_studied_at"] = now
    entry["last_studied_at"] = now
    review_days = args.review_days if args.review_days is not None else DEFAULT_REVIEW_DAYS
    entry["review_due_at"] = None if review_days < 0 else add_days_iso(review_days)
    entry["study_count"] += 1
    entry["status"] = new_status
    entry["last_mode"] = new_mode
    entry["mastery_score"] = normalize_mastery_score(args.mastery_score, max(entry["mastery_score"], 60))
    entry["last_summary"] = args.summary or "已完成一次语法学习记录写回。"
    entry["weak_reason"] = args.weak_reason if new_status == "weak" else None
    entry["confusions"] = merge_confusions(entry["confusions"], incoming_confusions, args.replace_confusions)
    entry["next_action"] = args.next_action or default_next_action(new_status, entry["grammar"])
    return entry


def apply_update(store: ProgressStore, data: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    entry = store.ensure_entry(data, args.grammar_id)
    now = utc_now_iso()

    if args.status is not None:
        entry["status"] = normalize_status(args.status, entry["status"])
    if args.mode is not None:
        entry["last_mode"] = normalize_mode(args.mode, entry["last_mode"])
    if args.summary is not None:
        entry["last_summary"] = args.summary
    if args.next_action is not None:
        entry["next_action"] = args.next_action
    if args.weak_reason is not None or entry["status"] != "weak":
        entry["weak_reason"] = args.weak_reason if entry["status"] == "weak" else None
    if args.mastery_score is not None:
        entry["mastery_score"] = normalize_mastery_score(args.mastery_score, entry["mastery_score"])
    if args.increment_count:
        entry["study_count"] += 1
        if entry["first_studied_at"] is None:
            entry["first_studied_at"] = now
        entry["last_studied_at"] = now
    if args.review_days is not None:
        entry["review_due_at"] = None if args.review_days < 0 else add_days_iso(args.review_days)

    incoming_confusions = clean_confusions(args.confusion)
    if incoming_confusions or args.replace_confusions:
        entry["confusions"] = merge_confusions(entry["confusions"], incoming_confusions, args.replace_confusions)

    return entry


def default_next_action(status: str, grammar: str) -> str:
    if status == "mastered":
        return f"将 `{grammar}` 纳入低频复习队列。"
    if status == "weak":
        return f"优先针对 `{grammar}` 做近义辨析和改错复习。"
    if status == "learning":
        return f"继续巩固 `{grammar}` 的核心含义与接续。"
    if status == "review_due":
        return f"安排 `{grammar}` 的下一次定向复习。"
    return f"可将 `{grammar}` 作为后续学习候选。"


def print_result(action: str, learner_id: str, path: Path, entry: dict[str, Any] | None, created: bool) -> None:
    relative_path = str(path)
    if "state" in path.parts:
        relative_path = f"state/{path.relative_to(path.parents[2])}"
    result = {
        "action": action,
        "learner_id": learner_id,
        "path": relative_path,
        "created": created,
    }
    if entry is not None:
        result["grammar_id"] = entry["grammar_id"]
        result["status"] = entry["status"]
        result["study_count"] = entry["study_count"]
        result["review_due_at"] = entry["review_due_at"]
    print(json.dumps(result, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="N1 grammar progress file manager")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="初始化 learner 级状态文件")
    init_parser.add_argument("--learner-id", required=True)
    init_parser.add_argument("--force", action="store_true", help="覆盖已有状态文件")

    complete_parser = subparsers.add_parser("complete", help="完成一次语法学习并写回状态")
    complete_parser.add_argument("--learner-id", required=True)
    complete_parser.add_argument("--grammar-id", required=True)
    complete_parser.add_argument("--status", choices=sorted(VALID_STATUSES))
    complete_parser.add_argument("--mode", choices=sorted(VALID_MODES))
    complete_parser.add_argument("--summary")
    complete_parser.add_argument("--mastery-score", type=int)
    complete_parser.add_argument("--review-days", type=int, default=DEFAULT_REVIEW_DAYS)
    complete_parser.add_argument("--confusion", action="append", help="可重复传入，或使用逗号分隔")
    complete_parser.add_argument("--replace-confusions", action="store_true")
    complete_parser.add_argument("--weak-reason")
    complete_parser.add_argument("--next-action")

    update_parser = subparsers.add_parser("update", help="更新已有语法点状态")
    update_parser.add_argument("--learner-id", required=True)
    update_parser.add_argument("--grammar-id", required=True)
    update_parser.add_argument("--status", choices=sorted(VALID_STATUSES))
    update_parser.add_argument("--mode", choices=sorted(VALID_MODES))
    update_parser.add_argument("--summary")
    update_parser.add_argument("--mastery-score", type=int)
    update_parser.add_argument("--review-days", type=int)
    update_parser.add_argument("--confusion", action="append", help="可重复传入，或使用逗号分隔")
    update_parser.add_argument("--replace-confusions", action="store_true")
    update_parser.add_argument("--weak-reason")
    update_parser.add_argument("--next-action")
    update_parser.add_argument("--increment-count", action="store_true")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    store = ProgressStore()

    if args.command == "init":
        data, target, created = store.load_or_init(args.learner_id)
        if target.exists() and not created and not args.force:
            print_result("init", args.learner_id, target, None, False)
            return 0
        data = store.build_initial_store(args.learner_id)
        store.save(data, target)
        print_result("init", args.learner_id, target, None, True)
        return 0

    data, target, created = store.load_or_init(args.learner_id)

    if args.command == "complete":
        entry = apply_complete(store, data, args)
        store.save(data, target)
        print_result("complete", args.learner_id, target, deepcopy(entry), created)
        return 0

    if args.command == "update":
        entry = apply_update(store, data, args)
        store.save(data, target)
        print_result("update", args.learner_id, target, deepcopy(entry), created)
        return 0

    parser.error(f"不支持的命令: {args.command}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
