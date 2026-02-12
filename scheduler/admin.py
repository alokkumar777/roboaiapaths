from django.contrib import admin
from .models import Teacher, Subject, Classroom, TimeSlot, TimetableEntry

admin.site.register(Teacher)
admin.site.register(Subject)
admin.site.register(Classroom)
admin.site.register(TimeSlot)
admin.site.register(TimetableEntry)
