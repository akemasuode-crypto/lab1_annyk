"""
grade_evaluator.py
------------------
African Leadership University – Intro to Python & Databases
Lab 1: Grade Evaluator

Reads grades.csv, validates data, calculates weighted GPA,
determines Pass/Fail status, and recommends resubmissions.
"""

import csv
import os
import sys

CSV_FILE = "grades.csv"

FORMATIVE_WEIGHT_TOTAL = 60
SUMMATIVE_WEIGHT_TOTAL = 40
PASS_THRESHOLD = 50.0  # minimum % in each category to pass


# ─────────────────────────────────────────────
# 1. FILE READING  (starter template logic)
# ─────────────────────────────────────────────

def load_grades(filepath):
    """Read grades.csv and return a list of assignment dicts.
    Handles missing file and empty file gracefully."""

    if not os.path.exists(filepath):
        print(f"[ERROR] File not found: '{filepath}'")
        print("  Please ensure grades.csv exists in the current directory.")
        sys.exit(1)

    assignments = []
    with open(filepath, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        # Check that the file has at least a header + one row
        rows = list(reader)
        if not rows:
            print("[WARNING] grades.csv is empty (no grade data found).")
            print("  The file may have just been reset by organizer.sh.")
            sys.exit(0)

        required_columns = {"assignment", "type", "score", "weight"}
        if not required_columns.issubset(set(reader.fieldnames or [])):
            print(f"[ERROR] CSV is missing required columns. Expected: {required_columns}")
            sys.exit(1)

        for row in rows:
            try:
                assignments.append({
                    "assignment": row["assignment"].strip(),
                    "type":       row["type"].strip().capitalize(),  # Formative / Summative
                    "score":      float(row["score"]),
                    "weight":     float(row["weight"]),
                })
            except ValueError as e:
                print(f"[ERROR] Could not parse row {row}: {e}")
                sys.exit(1)

    return assignments


# ─────────────────────────────────────────────
# 2. GRADE VALIDATION
# ─────────────────────────────────────────────

def validate_scores(assignments):
    """Ensure every score is between 0 and 100."""
    errors = []
    for a in assignments:
        if not (0 <= a["score"] <= 100):
            errors.append(
                f"  '{a['assignment']}' has invalid score {a['score']} (must be 0–100)"
            )
    return errors


# ─────────────────────────────────────────────
# 3. WEIGHT VALIDATION
# ─────────────────────────────────────────────

def validate_weights(assignments):
    """Verify total = 100, Formative = 60, Summative = 40."""
    errors = []

    total   = sum(a["weight"] for a in assignments)
    form_w  = sum(a["weight"] for a in assignments if a["type"] == "Formative")
    summ_w  = sum(a["weight"] for a in assignments if a["type"] == "Summative")

    if round(total, 2) != 100:
        errors.append(f"  Total weight is {total} (must equal 100)")
    if round(form_w, 2) != FORMATIVE_WEIGHT_TOTAL:
        errors.append(
            f"  Formative weights sum to {form_w} (must equal {FORMATIVE_WEIGHT_TOTAL})"
        )
    if round(summ_w, 2) != SUMMATIVE_WEIGHT_TOTAL:
        errors.append(
            f"  Summative weights sum to {summ_w} (must equal {SUMMATIVE_WEIGHT_TOTAL})"
        )

    return errors, form_w, summ_w


# ─────────────────────────────────────────────
# 4. GPA CALCULATION
# ─────────────────────────────────────────────

def calculate_results(assignments):
    """
    Returns:
      total_grade   – overall weighted percentage (0–100)
      form_grade    – formative weighted score as % of 60
      summ_grade    – summative weighted score as % of 40
      gpa           – GPA on a 5.0 scale
    """
    formative   = [a for a in assignments if a["type"] == "Formative"]
    summative   = [a for a in assignments if a["type"] == "Summative"]

    # Raw weighted scores (each score * its weight / 100)
    form_raw  = sum(a["score"] * a["weight"] / 100 for a in formative)
    summ_raw  = sum(a["score"] * a["weight"] / 100 for a in summative)

    total_grade = form_raw + summ_raw  # out of 100

    # Category percentages (score as % within their group)
    form_weight_total = sum(a["weight"] for a in formative)
    summ_weight_total = sum(a["weight"] for a in summative)

    form_pct = (form_raw / form_weight_total * 100) if form_weight_total else 0
    summ_pct = (summ_raw / summ_weight_total * 100) if summ_weight_total else 0

    gpa = (total_grade / 100) * 5.0

    return total_grade, form_pct, summ_pct, gpa


# ─────────────────────────────────────────────
# 5. PASS / FAIL DECISION
# ─────────────────────────────────────────────

def determine_status(form_pct, summ_pct):
    """Student passes only if BOTH categories are >= 50%."""
    passed = (form_pct >= PASS_THRESHOLD) and (summ_pct >= PASS_THRESHOLD)
    return "PASSED" if passed else "FAILED"


# ─────────────────────────────────────────────
# 6. RESUBMISSION LOGIC
# ─────────────────────────────────────────────

def find_resubmissions(assignments):
    """
    Resubmission is for failed Formative assignments only.
    'Failed' means score < 50.
    Among those, find the one(s) with the highest weight.
    """
    failed_formative = [
        a for a in assignments
        if a["type"] == "Formative" and a["score"] < PASS_THRESHOLD
    ]

    if not failed_formative:
        return []

    max_weight = max(a["weight"] for a in failed_formative)
    eligible   = [a for a in failed_formative if a["weight"] == max_weight]
    return eligible


# ─────────────────────────────────────────────
# 7. TRANSCRIPT DISPLAY
# ─────────────────────────────────────────────

def print_transcript(assignments, total_grade, form_pct, summ_pct, gpa, status, resubmit):
    """Print a structured transcript to the console."""

    sep = "=" * 58

    print(f"\n{sep}")
    print("        AFRICAN LEADERSHIP UNIVERSITY")
    print("          STUDENT GRADE TRANSCRIPT")
    print(sep)

    # ---- Assignment breakdown ----
    print(f"\n{'Assignment':<25} {'Type':<12} {'Score':>6}  {'Weight':>7}  {'Weighted':>9}")
    print("-" * 58)

    for a in assignments:
        weighted = a["score"] * a["weight"] / 100
        flag = "  ✗" if a["score"] < PASS_THRESHOLD else ""
        print(
            f"{a['assignment']:<25} {a['type']:<12} {a['score']:>5.1f}%  "
            f"{a['weight']:>6.1f}%  {weighted:>8.2f}{flag}"
        )

    print("-" * 58)

    # ---- Summary ----
    print(f"\n{'Category':<30} {'Score':>10}")
    print("-" * 42)
    print(f"{'Formative Score (out of 60%)':<30} {form_pct:>9.2f}%")
    print(f"{'Summative Score (out of 40%)':<30} {summ_pct:>9.2f}%")
    print(f"{'Overall Weighted Grade':<30} {total_grade:>9.2f}%")
    print(f"{'GPA (out of 5.0)':<30} {gpa:>9.2f}")
    print("-" * 42)

    # ---- Status ----
    status_label = "PASSED" if status == "PASSED" else "FAILED"
    print(f"\n  FINAL STATUS :  {status_label}")

    # ---- Pass/Fail breakdown ----
    form_label = "PASS" if form_pct >= PASS_THRESHOLD else "FAIL"
    summ_label = "PASS" if summ_pct >= PASS_THRESHOLD else "FAIL"
    print(f"  Formative    :  {form_label}  {form_pct:.2f}% (minimum required: {PASS_THRESHOLD}%)")
    print(f"  Summative    :  {summ_label}  {summ_pct:.2f}% (minimum required: {PASS_THRESHOLD}%)")

    # ---- Resubmission ----
    print(f"\n{'─' * 58}")
    if resubmit:
        print("  RESUBMISSION ELIGIBLE:")
        for a in resubmit:
            print(
                f"    • {a['assignment']}  "
                f"(score: {a['score']:.1f}%, weight: {a['weight']:.1f}%)"
            )
        print("  (Failed Formative assignment(s) with the highest weight)")
    else:
        print("  RESUBMISSION: None required — no failed Formative assignments.")

    print(f"{sep}\n")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    print("\n── Grade Evaluator ──────────────────────────────────")

    # 1. Load
    assignments = load_grades(CSV_FILE)
    print(f"  Loaded {len(assignments)} assignment(s) from '{CSV_FILE}'.")

    # 2. Validate scores
    score_errors = validate_scores(assignments)
    if score_errors:
        print("\n[ERROR] Invalid scores detected:")
        for e in score_errors:
            print(e)
        sys.exit(1)
    print("  ✓ Score validation passed.")

    # 3. Validate weights
    weight_errors, form_w, summ_w = validate_weights(assignments)
    if weight_errors:
        print("\n[ERROR] Weight validation failed:")
        for e in weight_errors:
            print(e)
        sys.exit(1)
    print(f"  ✓ Weight validation passed  "
          f"(Formative={form_w}%, Summative={summ_w}%, Total=100%).")

    # 4. Calculate
    total_grade, form_pct, summ_pct, gpa = calculate_results(assignments)

    # 5. Status
    status = determine_status(form_pct, summ_pct)

    # 6. Resubmission
    resubmit = find_resubmissions(assignments)

    # 7. Print transcript
    print_transcript(assignments, total_grade, form_pct, summ_pct, gpa, status, resubmit)


if __name__ == "__main__":
    main()