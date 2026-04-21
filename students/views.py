from django.db.models import Avg, Count, Q
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Student, Subject, Grade
from .serializers import (
    StudentSerializer, StudentDetailSerializer,
    SubjectSerializer, GradeSerializer,
)


# ── Student ViewSet ──────────────────────────────────────────────────────────
class StudentViewSet(viewsets.ModelViewSet):
    """
    CRUD for Students.

    GET    /api/students/              → list all students
    POST   /api/students/              → create student
    GET    /api/students/{id}/         → retrieve student (with grades)
    PUT    /api/students/{id}/         → full update
    PATCH  /api/students/{id}/         → partial update
    DELETE /api/students/{id}/         → delete

    GET    /api/students/{id}/grades/  → all grades of a student
    GET    /api/students/{id}/summary/ → GPA + grade breakdown
    GET    /api/students/search/?q=    → search by name / roll
    """
    queryset         = Student.objects.all()
    serializer_class = StudentSerializer
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ['name', 'roll_number', 'email', 'department']
    ordering_fields  = ['roll_number', 'name', 'semester', 'created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return StudentDetailSerializer
        return StudentSerializer

    # GET /api/students/{id}/grades/
    @action(detail=True, methods=['get'])
    def grades(self, request, pk=None):
        student = self.get_object()
        grades  = student.grades.select_related('subject').all()
        serializer = GradeSerializer(grades, many=True)
        return Response(serializer.data)

    # GET /api/students/{id}/summary/
    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        student = self.get_object()
        grades  = student.grades.all()
        total   = grades.count()

        if total == 0:
            return Response({'message': 'No grades found for this student.'})

        grade_distribution = {}
        for g in grades:
            grade_distribution[g.grade] = grade_distribution.get(g.grade, 0) + 1

        avg_marks = grades.aggregate(avg=Avg('marks'))['avg']

        return Response({
            'student'           : student.name,
            'roll_number'       : student.roll_number,
            'total_subjects'    : total,
            'average_marks'     : round(float(avg_marks), 2),
            'grade_distribution': grade_distribution,
            'passed'            : grades.exclude(grade='F').count(),
            'failed'            : grades.filter(grade='F').count(),
        })


# ── Subject ViewSet ──────────────────────────────────────────────────────────
class SubjectViewSet(viewsets.ModelViewSet):
    """
    CRUD for Subjects.

    GET    /api/subjects/          → list
    POST   /api/subjects/          → create
    GET    /api/subjects/{id}/     → retrieve
    PUT    /api/subjects/{id}/     → full update
    PATCH  /api/subjects/{id}/     → partial update
    DELETE /api/subjects/{id}/     → delete

    GET    /api/subjects/{id}/grades/  → all grades for this subject
    GET    /api/subjects/{id}/stats/   → subject-level statistics
    """
    queryset         = Subject.objects.all()
    serializer_class = SubjectSerializer
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ['name', 'code', 'department']
    ordering_fields  = ['code', 'name', 'semester', 'credits']

    @action(detail=True, methods=['get'])
    def grades(self, request, pk=None):
        subject    = self.get_object()
        grades     = subject.grades.select_related('student').all()
        serializer = GradeSerializer(grades, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        subject = self.get_object()
        grades  = subject.grades.all()
        total   = grades.count()

        if total == 0:
            return Response({'message': 'No grades recorded yet.'})

        avg = grades.aggregate(avg=Avg('marks'))['avg']
        grade_dist = {}
        for g in grades:
            grade_dist[g.grade] = grade_dist.get(g.grade, 0) + 1

        return Response({
            'subject'           : subject.name,
            'code'              : subject.code,
            'total_students'    : total,
            'average_marks'     : round(float(avg), 2),
            'grade_distribution': grade_dist,
            'pass_percentage'   : round(grades.exclude(grade='F').count() / total * 100, 1),
        })


# ── Grade ViewSet ─────────────────────────────────────────────────────────────
class GradeViewSet(viewsets.ModelViewSet):
    """
    CRUD for Grades.

    GET    /api/grades/                → list all grades
    POST   /api/grades/                → add a grade
    GET    /api/grades/{id}/           → retrieve
    PUT    /api/grades/{id}/           → full update
    PATCH  /api/grades/{id}/           → partial update
    DELETE /api/grades/{id}/           → delete

    Query params:
      ?student=<id>        → filter by student
      ?subject=<id>        → filter by subject
      ?exam_type=MID|FINAL → filter by exam type
      ?academic_year=      → filter by academic year
      ?grade=A+            → filter by letter grade
    """
    queryset         = Grade.objects.select_related('student', 'subject').all()
    serializer_class = GradeSerializer
    filter_backends  = [filters.OrderingFilter]
    ordering_fields  = ['marks', 'created_at', 'academic_year']

    def get_queryset(self):
        qs = super().get_queryset()
        params = self.request.query_params

        student_id    = params.get('student')
        subject_id    = params.get('subject')
        exam_type     = params.get('exam_type')
        academic_year = params.get('academic_year')
        grade         = params.get('grade')

        if student_id   : qs = qs.filter(student_id=student_id)
        if subject_id   : qs = qs.filter(subject_id=subject_id)
        if exam_type    : qs = qs.filter(exam_type=exam_type)
        if academic_year: qs = qs.filter(academic_year=academic_year)
        if grade        : qs = qs.filter(grade=grade)

        return qs

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Check for duplicate
        student_id    = request.data.get('student')
        subject_id    = request.data.get('subject')
        exam_type     = request.data.get('exam_type', 'FINAL')
        academic_year = request.data.get('academic_year', '2024-25')

        if Grade.objects.filter(
            student_id=student_id, subject_id=subject_id,
            exam_type=exam_type, academic_year=academic_year
        ).exists():
            return Response(
                {'error': 'Grade already exists for this student/subject/exam/year. Use PATCH to update.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# ── Dashboard summary view ───────────────────────────────────────────────────
from rest_framework.decorators import api_view

@api_view(['GET'])
def dashboard(request):
    """GET /api/dashboard/ — overall statistics."""
    total_students = Student.objects.count()
    total_subjects = Subject.objects.count()
    total_grades   = Grade.objects.count()

    dept_breakdown = (
        Student.objects
        .values('department')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    avg_marks_overall = Grade.objects.aggregate(avg=Avg('marks'))['avg']

    return Response({
        'total_students'    : total_students,
        'total_subjects'    : total_subjects,
        'total_grades'      : total_grades,
        'avg_marks_overall' : round(float(avg_marks_overall), 2) if avg_marks_overall else 0,
        'dept_breakdown'    : list(dept_breakdown),
    })
