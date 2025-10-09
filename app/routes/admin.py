from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models import Car, Booking, User, CarCategory, Review, CarFeature
from app import db
from functools import wraps
from datetime import datetime, timedelta
from sqlalchemy import func

bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/')
@login_required
@admin_required
def index():
    # Dashboard statistics
    total_cars = Car.query.count()
    total_users = User.query.count()
    total_bookings = Booking.query.count()
    pending_bookings = Booking.query.filter_by(status='pending').count()
    
    # Revenue statistics
    total_revenue = db.session.query(func.sum(Booking.total_price)).filter_by(payment_status='paid').scalar() or 0
    
    # Recent bookings
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(5).all()
    
    # Monthly revenue (last 6 months)
    monthly_revenue = []
    for i in range(6):
        month_start = datetime.now().replace(day=1) - timedelta(days=30*i)
        month_end = month_start.replace(day=28) + timedelta(days=4)
        month_end = month_end.replace(day=1) - timedelta(days=1)
        
        revenue = db.session.query(func.sum(Booking.total_price)).filter(
            Booking.payment_status == 'paid',
            Booking.created_at >= month_start,
            Booking.created_at <= month_end
        ).scalar() or 0
        
        monthly_revenue.append({
            'month': month_start.strftime('%B %Y'),
            'revenue': revenue
        })
    
    return render_template('admin/index.html', 
                         total_cars=total_cars, total_users=total_users,
                         total_bookings=total_bookings, pending_bookings=pending_bookings,
                         total_revenue=total_revenue, recent_bookings=recent_bookings,
                         monthly_revenue=monthly_revenue)

@bp.route('/categories')
@login_required
@admin_required
def categories():
    categories = CarCategory.query.all()
    return render_template('admin/categories.html', categories=categories)

@bp.route('/categories/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_category():
    if request.method == 'POST':
        category = CarCategory(
            name=request.form['name'],
            description=request.form['description']
        )
        db.session.add(category)
        db.session.commit()
        flash('Category added successfully!', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/add_category.html')

@bp.route('/categories/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_category(id):
    category = CarCategory.query.get_or_404(id)
    if request.method == 'POST':
        category.name = request.form['name']
        category.description = request.form['description']
        db.session.commit()
        flash('Category updated successfully!', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/edit_category.html', category=category)

@bp.route('/categories/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_category(id):
    category = CarCategory.query.get_or_404(id)
    if category.cars.count() > 0:
        flash('Cannot delete category with existing cars', 'error')
        return redirect(url_for('admin.categories'))
    db.session.delete(category)
    db.session.commit()
    flash('Category deleted successfully!', 'success')
    return redirect(url_for('admin.categories'))

@bp.route('/cars')
@login_required
@admin_required
def cars():
    cars = Car.query.all()
    return render_template('admin/cars.html', cars=cars)

@bp.route('/cars/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_car():
    if request.method == 'POST':
        car = Car(
            make=request.form['make'],
            model=request.form['model'],
            year=int(request.form['year']),
            price_per_day=float(request.form['price_per_day']),
            category_id=int(request.form['category_id']) if request.form['category_id'] else None,
            transmission=request.form['transmission'],
            fuel_type=request.form['fuel_type'],
            seats=int(request.form['seats']),
            mileage=request.form['mileage'],
            image_url=request.form['image_url'],
            description=request.form['description']
        )
        db.session.add(car)
        db.session.commit()
        
        # Add features
        features = request.form.getlist('features')
        for feature in features:
            if feature.strip():
                car_feature = CarFeature(
                    car_id=car.id,
                    feature_name=feature.strip(),
                    feature_value='Yes'
                )
                db.session.add(car_feature)
        
        db.session.commit()
        flash('Car added successfully!', 'success')
        return redirect(url_for('admin.cars'))
    
    categories = CarCategory.query.all()
    return render_template('admin/add_car.html', categories=categories)

@bp.route('/cars/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_car(id):
    car = Car.query.get_or_404(id)
    if request.method == 'POST':
        car.make = request.form['make']
        car.model = request.form['model']
        car.year = int(request.form['year'])
        car.price_per_day = float(request.form['price_per_day'])
        car.category_id = int(request.form['category_id']) if request.form['category_id'] else None
        car.transmission = request.form['transmission']
        car.fuel_type = request.form['fuel_type']
        car.seats = int(request.form['seats'])
        car.mileage = request.form['mileage']
        car.image_url = request.form['image_url']
        car.description = request.form['description']
        car.available = request.form.get('available') == 'on'
        
        # Update features
        CarFeature.query.filter_by(car_id=car.id).delete()
        features = request.form.getlist('features')
        for feature in features:
            if feature.strip():
                car_feature = CarFeature(
                    car_id=car.id,
                    feature_name=feature.strip(),
                    feature_value='Yes'
                )
                db.session.add(car_feature)
        
        db.session.commit()
        flash('Car updated successfully!', 'success')
        return redirect(url_for('admin.cars'))
    
    categories = CarCategory.query.all()
    return render_template('admin/edit_car.html', car=car, categories=categories)

@bp.route('/cars/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_car(id):
    car = Car.query.get_or_404(id)
    db.session.delete(car)
    db.session.commit()
    flash('Car deleted successfully!', 'success')
    return redirect(url_for('admin.cars'))

@bp.route('/bookings')
@login_required
@admin_required
def bookings():
    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return render_template('admin/bookings.html', bookings=bookings)

@bp.route('/bookings/<int:id>/update-status', methods=['POST'])
@login_required
@admin_required
def update_booking_status(id):
    booking = Booking.query.get_or_404(id)
    status = request.form['status']
    booking.status = status
    db.session.commit()
    flash('Booking status updated successfully!', 'success')
    return redirect(url_for('admin.bookings'))

@bp.route('/users')
@login_required
@admin_required
def users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@bp.route('/users/<int:id>/toggle-admin', methods=['POST'])
@login_required
@admin_required
def toggle_admin(id):
    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash('You cannot modify your own admin status', 'error')
        return redirect(url_for('admin.users'))
    
    user.is_admin = not user.is_admin
    db.session.commit()
    status = 'admin' if user.is_admin else 'user'
    flash(f'User {user.username} is now {status}', 'success')
    return redirect(url_for('admin.users'))

@bp.route('/reviews')
@login_required
@admin_required
def reviews():
    reviews = Review.query.order_by(Review.created_at.desc()).all()
    return render_template('admin/reviews.html', reviews=reviews)

@bp.route('/reviews/<int:id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_review(id):
    review = Review.query.get_or_404(id)
    review.is_approved = True
    db.session.commit()
    flash('Review approved successfully!', 'success')
    return redirect(url_for('admin.reviews'))

@bp.route('/reviews/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_review(id):
    review = Review.query.get_or_404(id)
    db.session.delete(review)
    db.session.commit()
    flash('Review deleted successfully!', 'success')
    return redirect(url_for('admin.reviews'))

@bp.route('/analytics')
@login_required
@admin_required
def analytics():
    # Popular cars
    popular_cars = db.session.query(
        Car, func.count(Booking.id).label('booking_count')
    ).join(Booking).group_by(Car.id).order_by(func.count(Booking.id).desc()).limit(5).all()
    
    # Revenue by category
    revenue_by_category = db.session.query(
        CarCategory.name, func.sum(Booking.total_price).label('total_revenue')
    ).join(Car).join(Booking).filter(Booking.payment_status == 'paid').group_by(CarCategory.id).all()
    
    return render_template('admin/analytics.html', 
                         popular_cars=popular_cars,
                         revenue_by_category=revenue_by_category) 