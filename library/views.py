from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Sum
from .models import Book, Member, BorrowRecord, BookReview, BookReservation
from .serializers import (
    BookSerializer, MemberSerializer, BorrowRecordSerializer,
    BorrowBookSerializer, ReturnBookSerializer, BookReviewSerializer,
    BookReservationSerializer
)

# Web Views
@login_required
def dashboard(request):
    total_books = Book.objects.count()
    total_members = Member.objects.count()
    active_borrows = BorrowRecord.objects.filter(is_returned=False).count()
    overdue_books = BorrowRecord.objects.filter(
        is_returned=False,
        due_date__lt=timezone.now()
    ).count()
    
    # New stats
    from django.db.models import Avg, Count
    total_reviews = BookReview.objects.count()
    avg_rating = BookReview.objects.aggregate(Avg('rating'))['rating__avg'] or 0
    pending_reservations = BookReservation.objects.filter(
        is_fulfilled=False,
        is_cancelled=False
    ).count()
    
    context = {
        'total_books': total_books,
        'total_members': total_members,
        'active_borrows': active_borrows,
        'overdue_books': overdue_books,
        'total_reviews': total_reviews,
        'average_rating': round(avg_rating, 1),
        'pending_reservations': pending_reservations,
    }
    return render(request, 'dashboard.html', context)

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def books_page(request):
    return render(request, 'books.html')

@login_required
def members_page(request):
    return render(request, 'members.html')

@login_required
def borrow_page(request):
    return render(request, 'borrow.html')

@login_required
def popular_books_page(request):
    return render(request, 'popular_books.html')

# API Views
class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Book.objects.all()
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(author__icontains=search)
            )
        return queryset

class MemberViewSet(viewsets.ModelViewSet):
    queryset = Member.objects.all()
    serializer_class = MemberSerializer
    permission_classes = [IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        try:
            data = request.data.copy()
            
            # Generate unique username from email
            email = data.get('email', '')
            base_username = email.split('@')[0]
            username = base_username
            
            # Make username unique if it already exists
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
            
            # Create a user account for the member
            user = User.objects.create_user(
                username=username,
                email=email,
                password='password123'
            )
            
            # Create member with the user
            member = Member.objects.create(
                user=user,
                name=data.get('name'),
                email=email,
                phone=data.get('phone')
            )
            
            serializer = self.get_serializer(member)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )

class BorrowRecordViewSet(viewsets.ModelViewSet):
    queryset = BorrowRecord.objects.all()
    serializer_class = BorrowRecordSerializer
    permission_classes = [IsAuthenticated]

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def borrow_book(request):
    try:
        data = request.data
        book_id = data.get('book_id')
        member_id = data.get('member_id')
        due_date = data.get('due_date')
        
        # Validate required fields
        if not all([book_id, member_id, due_date]):
            return Response(
                {'error': 'Missing required fields'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get book and member
        try:
            book = Book.objects.get(id=book_id)
            member = Member.objects.get(id=member_id)
        except Book.DoesNotExist:
            return Response(
                {'error': 'Book not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Member.DoesNotExist:
            return Response(
                {'error': 'Member not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check availability
        if book.available_copies <= 0:
            return Response(
                {'error': 'No copies available'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Parse due date
        from dateutil import parser
        try:
            due_date_parsed = parser.parse(due_date)
        except:
            # If dateutil not available, try Django's parser
            from django.utils.dateparse import parse_datetime
            due_date_parsed = parse_datetime(due_date)
            if not due_date_parsed:
                return Response(
                    {'error': 'Invalid date format'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Create borrow record
        borrow_record = BorrowRecord.objects.create(
            member=member,
            book=book,
            due_date=due_date_parsed
        )
        
        # Decrease available copies
        book.available_copies -= 1
        book.save()
        
        return Response(
            BorrowRecordSerializer(borrow_record).data,
            status=status.HTTP_201_CREATED
        )
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def return_book(request):
    try:
        data = request.data
        borrow_record_id = data.get('borrow_record_id')
        
        if not borrow_record_id:
            return Response(
                {'error': 'Missing borrow_record_id'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            borrow_record = BorrowRecord.objects.get(id=borrow_record_id)
        except BorrowRecord.DoesNotExist:
            return Response(
                {'error': 'Borrow record not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        if borrow_record.is_returned:
            return Response(
                {'error': 'Book already returned'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Mark as returned
        borrow_record.is_returned = True
        borrow_record.return_date = timezone.now()
        
        # Calculate late fee
        late_fee = borrow_record.calculate_late_fee()
        borrow_record.late_fee = late_fee
        borrow_record.save()
        
        # Increase available copies
        book = borrow_record.book
        book.available_copies += 1
        book.save()
        
        # Prepare response with late fee info
        response_data = BorrowRecordSerializer(borrow_record).data
        response_data['late_fee_calculated'] = late_fee
        response_data['days_overdue'] = borrow_record.get_days_overdue()
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )


# New ViewSets for Reviews and Reservations
class BookReviewViewSet(viewsets.ModelViewSet):
    queryset = BookReview.objects.all()
    serializer_class = BookReviewSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = BookReview.objects.all()
        book_id = self.request.query_params.get('book_id', None)
        if book_id:
            queryset = queryset.filter(book_id=book_id)
        return queryset

class BookReservationViewSet(viewsets.ModelViewSet):
    queryset = BookReservation.objects.all()
    serializer_class = BookReservationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = BookReservation.objects.filter(is_cancelled=False)
        member_id = self.request.query_params.get('member_id', None)
        if member_id:
            queryset = queryset.filter(member_id=member_id)
        return queryset

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def popular_books(request):
    """Get most borrowed books"""
    from django.db.models import Count
    
    books = Book.objects.annotate(
        borrow_count=Count('borrowrecord')
    ).order_by('-borrow_count')[:10]
    
    serializer = BookSerializer(books, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """Enhanced dashboard statistics"""
    from django.db.models import Avg, Count
    
    total_books = Book.objects.count()
    total_members = Member.objects.count()
    active_borrows = BorrowRecord.objects.filter(is_returned=False).count()
    overdue_books = BorrowRecord.objects.filter(
        is_returned=False,
        due_date__lt=timezone.now()
    ).count()
    
    # New stats
    total_reviews = BookReview.objects.count()
    avg_rating = BookReview.objects.aggregate(Avg('rating'))['rating__avg'] or 0
    pending_reservations = BookReservation.objects.filter(
        is_fulfilled=False, 
        is_cancelled=False
    ).count()
    total_late_fees = BorrowRecord.objects.filter(
        late_fee__gt=0
    ).aggregate(Sum('late_fee'))['late_fee__sum'] or 0
    unpaid_late_fees = BorrowRecord.objects.filter(
        late_fee__gt=0,
        late_fee_paid=False
    ).aggregate(Sum('late_fee'))['late_fee__sum'] or 0
    
    # Genre distribution
    genre_stats = Book.objects.values('genre').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # Most active members
    active_members = Member.objects.annotate(
        borrow_count=Count('borrowrecord')
    ).order_by('-borrow_count')[:5]
    
    return Response({
        'total_books': total_books,
        'total_members': total_members,
        'active_borrows': active_borrows,
        'overdue_books': overdue_books,
        'total_reviews': total_reviews,
        'average_rating': round(avg_rating, 1),
        'pending_reservations': pending_reservations,
        'total_late_fees': float(total_late_fees),
        'unpaid_late_fees': float(unpaid_late_fees),
        'genre_distribution': list(genre_stats),
        'active_members': [{'name': m.name, 'borrows': m.borrow_count} for m in active_members]
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reserve_book(request):
    """Reserve a book that's currently unavailable"""
    try:
        book_id = request.data.get('book_id')
        member_id = request.data.get('member_id')
        
        book = Book.objects.get(id=book_id)
        member = Member.objects.get(id=member_id)
        
        # Check if already reserved
        existing = BookReservation.objects.filter(
            book=book,
            member=member,
            is_fulfilled=False,
            is_cancelled=False
        ).exists()
        
        if existing:
            return Response(
                {'error': 'You already have a pending reservation for this book'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reservation = BookReservation.objects.create(
            book=book,
            member=member
        )
        
        return Response(
            BookReservationSerializer(reservation).data,
            status=status.HTTP_201_CREATED
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
