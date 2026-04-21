from rest_framework import serializers
from .models import Student, Subject, Grade


class StudentSerializer(serializers.ModelSerializer):
    """Full student serializer for create / update / list."""
    grade_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model  = Student
        fields = [
            'id', 'roll_number', 'name', 'email',
            'department', 'semester', 'phone',
            'grade_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_grade_count(self, obj):
        return obj.grades.count()

    def validate_semester(self, value):
        if not (1 <= value <= 8):
            raise serializers.ValidationError("Semester must be between 1 and 8.")
        return value

    def validate_roll_number(self, value):
        return value.upper().strip()


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Subject
        fields = ['id', 'code', 'name', 'credits', 'department', 'semester', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_credits(self, value):
        if not (1 <= value <= 6):
            raise serializers.ValidationError("Credits must be between 1 and 6.")
        return value

    def validate_code(self, value):
        return value.upper().strip()


class GradeSerializer(serializers.ModelSerializer):
    # Nested read-only info (for GET responses)
    student_name    = serializers.CharField(source='student.name',       read_only=True)
    student_roll    = serializers.CharField(source='student.roll_number', read_only=True)
    subject_name    = serializers.CharField(source='subject.name',       read_only=True)
    subject_code    = serializers.CharField(source='subject.code',       read_only=True)

    class Meta:
        model  = Grade
        fields = [
            'id',
            'student', 'student_name', 'student_roll',
            'subject', 'subject_name', 'subject_code',
            'marks', 'grade', 'exam_type', 'academic_year',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'grade', 'created_at', 'updated_at']

    def validate_marks(self, value):
        if not (0 <= float(value) <= 100):
            raise serializers.ValidationError("Marks must be between 0 and 100.")
        return value


class StudentDetailSerializer(StudentSerializer):
    """Student with full grade list (used in retrieve)."""
    grades = GradeSerializer(many=True, read_only=True)

    class Meta(StudentSerializer.Meta):
        fields = StudentSerializer.Meta.fields + ['grades']
