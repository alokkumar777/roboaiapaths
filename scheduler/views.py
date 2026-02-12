from django.shortcuts import render
from scheduler.ai_engine import generate_timetable
from scheduler.models import TimetableEntry

# Create your views here.
def generate_timetable_view(request):
    """
    Clears old timetable and generates a new one
    """

    # 1. Clear existing timetable
    TimetableEntry.objects.all().delete()

    # 2. Run AI engine
    generated_entries = generate_timetable()

    # 3. Send data to template
    context = {
        'entries': generated_entries
    }

    return render(request, 'scheduler/timetable.html', context)
