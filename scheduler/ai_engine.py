from scheduler.models import (
    Teacher,
    Subject,
    Classroom,
    TimeSlot,
    TimetableEntry
)

def is_teacher_conflict(teacher, timeslot):
    """
    Returns True if teacher is already assigned in the given timeslot
    """
    return TimetableEntry.objects.filter(
        teacher=teacher,
        timeslot=timeslot
    ).exists()

def is_classroom_conflict(classroom, timeslot):
    """
    Returns True if classroom is already occupied in the given timeslot
    """
    return TimetableEntry.objects.filter(
        classroom=classroom,
        timeslot=timeslot
    ).exists()

def has_conflict(teacher, classroom, timeslot):
    """
    Checks if assigning this combination causes any conflict
    """
    if is_teacher_conflict(teacher, timeslot):
        return True

    if is_classroom_conflict(classroom, timeslot):
        return True

    return False

def get_teacher_current_load(teacher):
    """
    Returns number of timetable entries already assigned to the teacher
    """
    return TimetableEntry.objects.filter(teacher=teacher).count()

def is_teacher_repeated_same_day(teacher, timeslot):
    """
    Returns True if teacher already has a class on the same day
    """
    return TimetableEntry.objects.filter(
        teacher=teacher,
        timeslot__day=timeslot.day
    ).exists()

def calculate_score(teacher, classroom, timeslot):
    """
    Lower score = better assignment
    """
    score = 0

    # 1. Teacher workload penalty
    current_load = get_teacher_current_load(teacher)

    if current_load >= teacher.max_hours_per_week:
        score += 50  # heavy penalty
    else:
        score += current_load * 2  # gradual penalty

    # 2. Same day repetition penalty
    if is_teacher_repeated_same_day(teacher, timeslot):
        score += 10

    # 3. Small random noise (optional later)
    # score += random.randint(0, 2)

    return score

def evaluate_assignment(teacher, classroom, timeslot):
    """
    Returns score if valid, else returns None
    """
    from scheduler.ai_engine import has_conflict

    if has_conflict(teacher, classroom, timeslot):
        return None

    return calculate_score(teacher, classroom, timeslot)

def generate_timetable():
    """
    Main function to generate timetable entries
    """
    subjects = Subject.objects.all()
    teachers = Teacher.objects.all()
    classrooms = Classroom.objects.all()
    timeslots = TimeSlot.objects.all()

    generated_entries = []

    for subject in subjects:
        hours_needed = subject.weekly_hours

        for _ in range(hours_needed):
            best_option = None
            best_score = float('inf')

            # Try all combinations
            for teacher in teachers:
                for classroom in classrooms:
                    for timeslot in timeslots:
                        from scheduler.ai_engine import evaluate_assignment

                        score = evaluate_assignment(teacher, classroom, timeslot)

                        if score is None:
                            continue  # conflict, skip

                        if score < best_score:
                            best_score = score
                            best_option = (teacher, classroom, timeslot)
            if best_option:
                teacher, classroom, timeslot = best_option
                entry = TimetableEntry.objects.create(
                    teacher=teacher,
                    subject=subject,
                    classroom=classroom,
                    timeslot=timeslot
                )
                generated_entries.append(entry)
            else:
                print(f"No valid slot found for subject {subject}")

    return generated_entries

generate_timetable()
