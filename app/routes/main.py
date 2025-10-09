from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app.models import Car, Booking, CarCategory, Review, Favorite, CarFeature
from app import db
from datetime import datetime
from sqlalchemy import or_, and_

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    cars = Car.query.filter_by(available=True).limit(6).all()
    categories = CarCategory.query.all()
    return render_template('index.html', cars=cars, categories=categories)

@bp.route('/cars')
def cars():
    make = request.args.get('make', '')
    model = request.args.get('model', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    category_id = request.args.get('category_id', type=int)
    transmission = request.args.get('transmission', '')
    fuel_type = request.args.get('fuel_type', '')
    seats = request.args.get('seats', type=int)
    sort_by = request.args.get('sort_by', 'name')
    sort_order = request.args.get('sort_order', 'asc')

    query = Car.query.filter_by(available=True)
    
    if make:
        query = query.filter(Car.make.ilike(f'%{make}%'))
    if model:
        query = query.filter(Car.model.ilike(f'%{model}%'))
    if min_price is not None:
        query = query.filter(Car.price_per_day >= min_price)
    if max_price is not None:
        query = query.filter(Car.price_per_day <= max_price)
    if category_id:
        query = query.filter(Car.category_id == category_id)
    if transmission:
        query = query.filter(Car.transmission == transmission)
    if fuel_type:
        query = query.filter(Car.fuel_type == fuel_type)
    if seats:
        query = query.filter(Car.seats >= seats)

    # Sorting
    if sort_by == 'price':
        if sort_order == 'desc':
            query = query.order_by(Car.price_per_day.desc())
        else:
            query = query.order_by(Car.price_per_day.asc())
    elif sort_by == 'rating':
        # This would need a more complex query for average rating
        query = query.order_by(Car.id.asc())
    else:
        if sort_order == 'desc':
            query = query.order_by(Car.make.desc())
        else:
            query = query.order_by(Car.make.asc())

    cars = query.all()
    categories = CarCategory.query.all()
    
    return render_template('cars.html', cars=cars, categories=categories, 
                         make=make, model=model, min_price=min_price, max_price=max_price,
                         category_id=category_id, transmission=transmission, fuel_type=fuel_type,
                         seats=seats, sort_by=sort_by, sort_order=sort_order)

@bp.route('/car/<int:id>')
def car_detail(id):
    car = Car.query.get_or_404(id)
    reviews = Review.query.filter_by(car_id=id, is_approved=True).order_by(Review.created_at.desc()).limit(5).all()
    is_favorite = False
    if current_user.is_authenticated:
        is_favorite = Favorite.query.filter_by(user_id=current_user.id, car_id=id).first() is not None
    
    return render_template('car_detail.html', car=car, reviews=reviews, is_favorite=is_favorite)

@bp.route('/book/<int:car_id>', methods=['GET', 'POST'])
@login_required
def book_car(car_id):
    car = Car.query.get_or_404(car_id)
    
    if request.method == 'POST':
        start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d')
        end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d')
        
        if start_date >= end_date:
            flash('End date must be after start date', 'error')
            return redirect(url_for('main.book_car', car_id=car_id))
        
        if start_date < datetime.now().date():
            flash('Start date cannot be in the past', 'error')
            return redirect(url_for('main.book_car', car_id=car_id))
        
        # Check if car is available for the selected dates
        conflicting_booking = Booking.query.filter(
            Booking.car_id == car_id,
            Booking.status.in_(['pending', 'confirmed']),
            or_(
                and_(Booking.start_date <= start_date, Booking.end_date > start_date),
                and_(Booking.start_date < end_date, Booking.end_date >= end_date),
                and_(Booking.start_date >= start_date, Booking.end_date <= end_date)
            )
        ).first()
        
        if conflicting_booking:
            flash('Car is not available for the selected dates', 'error')
            return redirect(url_for('main.book_car', car_id=car_id))
        
        days = (end_date - start_date).days
        total_price = days * car.price_per_day
        
        booking = Booking(
            user_id=current_user.id,
            car_id=car_id,
            start_date=start_date,
            end_date=end_date,
            total_price=total_price,
            notes=request.form.get('notes', '')
        )
        
        db.session.add(booking)
        db.session.commit()
        
        flash('Booking successful! Please complete payment.', 'success')
        return redirect(url_for('main.my_bookings'))
    
    return render_template('book_car.html', car=car)

@bp.route('/my-bookings')
@login_required
def my_bookings():
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.created_at.desc()).all()
    return render_template('my_bookings.html', bookings=bookings)

@bp.route('/favorites')
@login_required
def my_favorites():
    favorites = Favorite.query.filter_by(user_id=current_user.id).all()
    cars = [favorite.car for favorite in favorites]
    return render_template('favorites.html', cars=cars)

@bp.route('/favorite/<int:car_id>', methods=['POST'])
@login_required
def toggle_favorite(car_id):
    existing_favorite = Favorite.query.filter_by(user_id=current_user.id, car_id=car_id).first()
    
    if existing_favorite:
        db.session.delete(existing_favorite)
        db.session.commit()
        return jsonify({'status': 'removed', 'message': 'Removed from favorites'})
    else:
        favorite = Favorite(user_id=current_user.id, car_id=car_id)
        db.session.add(favorite)
        db.session.commit()
        return jsonify({'status': 'added', 'message': 'Added to favorites'})

@bp.route('/review/<int:booking_id>', methods=['GET', 'POST'])
@login_required
def add_review(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    
    if booking.user_id != current_user.id:
        flash('You can only review your own bookings', 'error')
        return redirect(url_for('main.my_bookings'))
    
    if booking.status != 'completed':
        flash('You can only review completed bookings', 'error')
        return redirect(url_for('main.my_bookings'))
    
    existing_review = Review.query.filter_by(booking_id=booking_id).first()
    if existing_review:
        flash('You have already reviewed this booking', 'error')
        return redirect(url_for('main.my_bookings'))
    
    if request.method == 'POST':
        rating = int(request.form['rating'])
        comment = request.form['comment']
        
        review = Review(
            user_id=current_user.id,
            car_id=booking.car_id,
            booking_id=booking_id,
            rating=rating,
            comment=comment
        )
        
        db.session.add(review)
        db.session.commit()
        
        flash('Review submitted successfully!', 'success')
        return redirect(url_for('main.my_bookings'))
    
    return render_template('add_review.html', booking=booking)

@bp.route('/api/car-availability/<int:car_id>')
def car_availability(car_id):
    car = Car.query.get_or_404(car_id)
    bookings = Booking.query.filter_by(car_id=car_id, status='confirmed').all()
    
    availability = []
    for booking in bookings:
        availability.append({
            'start_date': booking.start_date.strftime('%Y-%m-%d'),
            'end_date': booking.end_date.strftime('%Y-%m-%d')
        })
    
    return jsonify(availability) 