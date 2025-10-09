from app import create_app, db
from app.models import User, Car, CarCategory, CarFeature, Booking, Review, Favorite
from werkzeug.security import generate_password_hash

app = create_app()

def init_database():
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Create admin user if not exists
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email='admin@carrental.com',
                is_admin=True
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            print("Created admin user: admin/admin123")
        
        # Create sample categories
        categories_data = [
            {'name': 'Economy', 'description': 'Budget-friendly, fuel-efficient cars'},
            {'name': 'Standard', 'description': 'Mid-range, comfortable vehicles'},
            {'name': 'Luxury', 'description': 'Premium, high-end automobiles'},
            {'name': 'SUV', 'description': 'Sport utility vehicles for families'},
            {'name': 'Sports', 'description': 'High-performance, fast cars'}
        ]
        
        for cat_data in categories_data:
            category = CarCategory.query.filter_by(name=cat_data['name']).first()
            if not category:
                category = CarCategory(**cat_data)
                db.session.add(category)
                print(f"Created category: {cat_data['name']}")
        
        # Reset existing car-related data (reviews, favorites, bookings, features, cars)
        # This ensures we replace previous sample cars with the new Indian models
        Review.query.delete()
        Favorite.query.delete()
        Booking.query.delete()
        CarFeature.query.delete()
        Car.query.delete()
        db.session.commit()
        
        # Create Indian market sample cars
        cars_data = [
            {
                'make': 'Maruti Suzuki', 'model': 'Swift', 'year': 2024, 'price_per_day': 35.00,
                'transmission': 'Manual', 'fuel_type': 'Petrol', 'seats': 5, 'mileage': '6,000 km',
                'image_url': 'https://images.unsplash.com/photo-1619767886558-efdc259cde1a?w=400',
                'description': 'Popular hatchback known for reliability and fuel efficiency.',
                'category_name': 'Standard',
                'features': ['Air Conditioning', 'Bluetooth', 'ABS', 'Dual Airbags']
            },
            {
                'make': 'Hyundai', 'model': 'i20', 'year': 2023, 'price_per_day': 40.00,
                'transmission': 'Manual', 'fuel_type': 'Petrol', 'seats': 5, 'mileage': '10,000 km',
                'image_url': 'https://images.unsplash.com/photo-1606923829579-0cb981a83e2d?w=400',
                'description': 'Premium hatchback with feature-rich interiors and refined drive.',
                'category_name': 'Standard',
                'features': ['Touchscreen Infotainment', 'Android Auto', 'Apple CarPlay', 'Rear Camera']
            },
            {
                'make': 'Tata', 'model': 'Nexon', 'year': 2024, 'price_per_day': 55.00,
                'transmission': 'Automatic', 'fuel_type': 'Petrol', 'seats': 5, 'mileage': '8,500 km',
                'image_url': 'https://images.unsplash.com/photo-1639225271097-52e9299a678a?w=400',
                'description': 'Compact SUV with 5-star safety rating and modern tech.',
                'category_name': 'SUV',
                'features': ['Sunroof', 'ESP', 'Hill Assist', 'Connected Car Tech']
            },
            {
                'make': 'Hyundai', 'model': 'Creta', 'year': 2024, 'price_per_day': 65.00,
                'transmission': 'Automatic', 'fuel_type': 'Diesel', 'seats': 5, 'mileage': '7,200 km',
                'image_url': 'https://images.unsplash.com/photo-1605515299383-45f7d9e02bce?w=400',
                'description': 'Best-selling mid-size SUV with premium comfort and features.',
                'category_name': 'SUV',
                'features': ['Panoramic Sunroof', 'Ventilated Seats', 'Rear Camera', 'Cruise Control']
            },
            {
                'make': 'Mahindra', 'model': 'XUV700', 'year': 2023, 'price_per_day': 85.00,
                'transmission': 'Automatic', 'fuel_type': 'Diesel', 'seats': 7, 'mileage': '12,000 km',
                'image_url': 'https://images.unsplash.com/photo-1571601035454-52f0b84c6f1b?w=400',
                'description': 'Feature-packed 7-seater SUV with powerful performance.',
                'category_name': 'SUV',
                'features': ['ADAS', 'Dual HD Screens', 'Premium Sound', '360° Camera']
            },
            {
                'make': 'Toyota', 'model': 'Innova Crysta', 'year': 2022, 'price_per_day': 90.00,
                'transmission': 'Automatic', 'fuel_type': 'Diesel', 'seats': 7, 'mileage': '20,000 km',
                'image_url': 'https://images.unsplash.com/photo-1605515299642-c2aa8065cd35?w=400',
                'description': 'Premium MPV ideal for family and business trips with excellent comfort.',
                'category_name': 'Luxury',
                'features': ['Captain Seats', 'Rear AC', 'Ambient Lighting', 'Cruise Control']
            },
            {
                'make': 'Mahindra', 'model': 'Thar', 'year': 2023, 'price_per_day': 75.00,
                'transmission': 'Manual', 'fuel_type': 'Diesel', 'seats': 4, 'mileage': '9,000 km',
                'image_url': 'https://images.unsplash.com/photo-1612910895324-3de2a3f8b80b?w=400',
                'description': 'Iconic off-roader perfect for adventure trips and rugged terrain.',
                'category_name': 'Sports',
                'features': ['4x4', 'Removable Roof', 'Water Wading', 'Traction Control']
            }
        ]
        
        for car_data in cars_data:
            category_name = car_data.pop('category_name')
            features = car_data.pop('features')
            
            category = CarCategory.query.filter_by(name=category_name).first()
            car_data['category_id'] = category.id if category else None
            
            car = Car.query.filter_by(make=car_data['make'], model=car_data['model']).first()
            if not car:
                car = Car(**car_data)
                db.session.add(car)
                db.session.flush()  # Get the car ID
                
                # Add features
                for feature_name in features:
                    car_feature = CarFeature(
                        car_id=car.id,
                        feature_name=feature_name,
                        feature_value='Yes'
                    )
                    db.session.add(car_feature)
                
                print(f"Created car: {car_data['make']} {car_data['model']}")
        
        # Create sample user
        sample_user = User.query.filter_by(username='user').first()
        if not sample_user:
            sample_user = User(
                username='user',
                email='user@example.com',
                phone='+1234567890',
                address='123 Main St, City, State 12345'
            )
            sample_user.set_password('user123')
            db.session.add(sample_user)
            print("Created sample user: user/user123")
        
        db.session.commit()
        print("\nDatabase initialized successfully!")
        print("\nSample login credentials:")
        print("Admin: admin/admin123")
        print("User: user/user123")

if __name__ == '__main__':
    init_database()
