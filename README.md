# Lab 1: Grade Evaluator & Archiver
African Leadership University - Introduction to Python Programming and Databases
BSE Year 1 | Trimester 2

## How to Run the Python Script
python grade-evaluator.py

## How to Run the Shell Script
bash organizer.sh

## How the Scripts Work
The grades.csv file contains student assignment scores and weights.
The Python script reads the file, validates all scores and weights,
calculates the weighted GPA using GPA = (Total Grade / 100) * 5.0,
and determines if the student passed or failed based on scoring
at least 50% in both Formative and Summative categories separately.

The organizer.sh script archives the current grades.csv file by
renaming it with a timestamp and moving it to an archive folder,
then creates a fresh empty grades.csv ready for the next student.