from django.db import models


class Department(models.TextChoices):
    CSE  = 'CSE',  'Computer Science'
    ECE  = 'ECE',  'Electronics & Communication'
    MECH = 'MECH', 'Mechanical'
    CIVIL= 'CIVIL','Civil'
    IT   = 'IT',   'Information Technology'
    EEE  = 'EEE',  'Electrical & Electronics'


class Student(models.Model):
    roll_number = models.CharField(max_length=20, unique=True)
    name        = models.CharField(max_length=100)
    email       = models.EmailField(unique=True)
    department  = models.CharField(max_length=10, choices=Department.choices)
    semester    = models.PositiveSmallIntegerField()          # 1 – 8
    phone       = models.CharField(max_length=15, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['roll_number']

    def __str__(self):
        return f"{self.roll_number} – {self.name}"


class Subject(models.Model):
    code        = models.CharField(max_length=15, unique=True)
    name        = models.CharField(max_length=100)
    credits     = models.PositiveSmallIntegerField(default=3)
    department  = models.CharField(max_length=10, choices=Department.choices)
    semester    = models.PositiveSmallIntegerField()
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} – {self.name}"


def get_letter_grade(marks: float) -> str:
    """Convert numeric marks (0-100) to letter grade."""
    if marks >= 90: return 'O'
    if marks >= 80: return 'A+'
    if marks >= 70: return 'A'
    if marks >= 60: return 'B+'
    if marks >= 50: return 'B'
    if marks >= 40: return 'C'
    return 'F'


class Grade(models.Model):
    student     = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='grades')
    subject     = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='grades')
    marks       = models.DecimalField(max_digits=5, decimal_places=2)   # 0.00 – 100.00
    grade       = models.CharField(max_length=3, editable=False)         # auto-computed
    exam_type   = models.CharField(
        max_length=20,
        choices=[('MID', 'Mid Term'), ('FINAL', 'Final'), ('INTERNAL', 'Internal')],
        default='FINAL'
    )
    academic_year = models.CharField(max_length=10, default='2024-25')
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'subject', 'exam_type', 'academic_year')
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        # Auto-calculate letter grade before saving
        self.grade = get_letter_grade(float(self.marks))
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.roll_number} | {self.subject.code} | {self.marks} ({self.grade})"
