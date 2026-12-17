from django.core.management.base import BaseCommand
from store.models import Category, Occasion, FrameMaterial, FrameColor, FramePattern, FrameSize, Product, Coupon, Review, Order, OrderItem, Customization

class Command(BaseCommand):
    help = 'Seeds initial sample data for Frzee / Sathish Frames Trichy'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE("Seeding Frzee / Sathish Frames Trichy data..."))

        # 1. Categories
        categories_data = [
            ("Wooden Frames", "Classic handcrafted teakwood, walnut, and pine frames.", "https://images.unsplash.com/photo-1513519245088-0e12902e5a38?w=800&auto=format&fit=crop&q=80"),
            ("Acrylic Frames", "Ultra-clear crystal acrylic borderless floating frames.", "https://images.unsplash.com/photo-1544816155-12df9643f363?w=800&auto=format&fit=crop&q=80"),
            ("LED Frames", "Warm ambient backlit LED photo frames for glowing memories.", "https://images.unsplash.com/photo-1579783902614-a3fb3927b675?w=800&auto=format&fit=crop&q=80"),
            ("Collage Frames", "Multi-photo grid frames to tell your family and journey stories.", "https://images.unsplash.com/photo-1582562124811-c09040d0a901?w=800&auto=format&fit=crop&q=80"),
            ("Metal Frames", "Sleek aluminum metal framed photo prints.", "https://images.unsplash.com/photo-1577083552431-6e5fd01aa342?w=800&auto=format&fit=crop&q=80"),
        ]

        cat_objs = {}
        for name, desc, img in categories_data:
            cat, _ = Category.objects.get_or_create(name=name, defaults={'description': desc, 'image_url': img})
            cat_objs[name] = cat

        # 1.5 Occasions
        occasions_data = [
            ("Birthday", "Personalized photo frames for birthday celebrations & gifts.", "https://images.unsplash.com/photo-1513151233558-d860c5398176?w=800&auto=format&fit=crop&q=80"),
            ("Anniversary", "Romantic couple anniversary frames with custom date & quotes.", "https://images.unsplash.com/photo-1518199266791-5375a83190b7?w=800&auto=format&fit=crop&q=80"),
            ("Wedding", "Grand Tamil marriage ceremony & reception portrait frames.", "https://images.unsplash.com/photo-1519741497674-611481863552?w=800&auto=format&fit=crop&q=80"),
            ("Friendship", "Memory grid & Polaroid frames to celebrate true friends.", "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800&auto=format&fit=crop&q=80"),
            ("Family", "Heartwarming family tree and multi-collage memory frames.", "https://images.unsplash.com/photo-1582562124811-c09040d0a901?w=800&auto=format&fit=crop&q=80"),
        ]
        occ_objs = {}
        for name, desc, img in occasions_data:
            occ, _ = Occasion.objects.get_or_create(name=name, defaults={'description': desc, 'image_url': img})
            occ_objs[name] = occ

        # 2. Materials
        materials_data = [
            ("Wooden", "Premium solid wood finish", 0.00),
            ("Acrylic", "Clear glossy crystal acrylic", 250.00),
            ("Metal", "Sleek aluminum metal frame", 450.00),
            ("MDF", "Sturdy lightweight engineered wood", 100.00),
            ("Glass Cover", "Anti-reflective glass front protection", 200.00),
        ]
        mat_objs = {}
        for name, desc, price in materials_data:
            mat, _ = FrameMaterial.objects.get_or_create(name=name, defaults={'description': desc, 'price_modifier': price})
            mat_objs[name] = mat

        # 3. Colors
        colors_data = [
            ("Matte Black", "#111111"),
            ("Natural Wood", "#8B5A2B"),
            ("Crisp White", "#FFFFFF"),
            ("Royal Gold", "#D4AF37"),
            ("Burgundy Rose", "#7B1E3A"),
            ("Walnut Brown", "#5C4033"),
        ]
        for name, hex_code in colors_data:
            FrameColor.objects.get_or_create(name=name, defaults={'hex_code': hex_code})

        # 3.5 Frame Patterns / Designs
        patterns_data = [
            ("Solid Matte", "solid", "Clean smooth modern border design", 0.00),
            ("Natural Wood Grain", "wood_grain", "Realistic teakwood & oak timber grain texture", 100.00),
            ("Ornate Temple Gold", "ornate_gold", "Traditional South Indian metallic gold carving filigree", 250.00),
            ("Metallic Brushed Aluminum", "metallic", "Sleek horizontal brushed metal texture", 150.00),
            ("Baroque Carved Vintage", "baroque", "Classic European royal Baroque carved border", 200.00),
            ("Spotify Style Layout", "spotify", "Custom song wave & QR style photo layout", 150.00),
            ("Polaroid Style Layout", "polaroid", "Classic vintage white border Polaroid print", 80.00),
        ]
        for name, code, desc, p_mod in patterns_data:
            FramePattern.objects.get_or_create(code=code, defaults={'name': name, 'description': desc, 'price_modifier': p_mod})

        # 4. Sizes
        sizes_data = [
            ("4 × 6 inch", 4, 6, 349.00),
            ("6 × 8 inch", 6, 8, 499.00),
            ("8 × 10 inch", 8, 10, 599.00),
            ("10 × 12 inch", 10, 12, 799.00),
            ("12 × 18 inch", 12, 18, 999.00),
            ("16 × 20 inch", 16, 20, 1499.00),
            ("20 × 30 inch", 20, 30, 2199.00),
        ]
        default_size_obj = None
        for name, w, h, base_p in sizes_data:
            sz, _ = FrameSize.objects.get_or_create(name=name, defaults={'width_inches': w, 'height_inches': h, 'base_price': base_p})
            if name == "12 × 18 inch":
                default_size_obj = sz

        # 5. Products
        products_data = [
            {
                "name": "Couple Memory Memory Frame",
                "category": cat_objs["Wooden Frames"],
                "occasion": occ_objs["Anniversary"],
                "description": "Elegant Teakwood frame designed for anniversary memories. Includes custom couple name & marriage date engraving.",
                "price": 799.00,
                "discount_price": 599.00,
                "image_url": "https://images.unsplash.com/photo-1518199266791-5375a83190b7?w=800&auto=format&fit=crop&q=80",
                "rating": 4.9,
                "is_featured": True
            },
            {
                "name": "Kaveri Glowing LED Photo Frame",
                "category": cat_objs["LED Frames"],
                "occasion": occ_objs["Birthday"],
                "description": "Soft warm backlit LED photo frame for glowing nightstand memories. Perfect personalized birthday gift.",
                "price": 1499.00,
                "discount_price": 1199.00,
                "image_url": "https://images.unsplash.com/photo-1579783902614-a3fb3927b675?w=800&auto=format&fit=crop&q=80",
                "rating": 5.0,
                "is_featured": True
            },
            {
                "name": "Crystal 3D Floating Acrylic Frame",
                "category": cat_objs["Acrylic Frames"],
                "occasion": occ_objs["Wedding"],
                "description": "Double-layered 5mm crystal acrylic floating frame with stainless brass standoff mounts.",
                "price": 1699.00,
                "discount_price": 1299.00,
                "image_url": "https://images.unsplash.com/photo-1544816155-12df9643f363?w=800&auto=format&fit=crop&q=80",
                "rating": 4.8,
                "is_featured": True
            },
            {
                "name": "Grand Tamil Wedding Multi-Collage Frame",
                "category": cat_objs["Collage Frames"],
                "occasion": occ_objs["Wedding"],
                "description": "6-in-1 wedding photo grid frame with royal gold filigree pattern border.",
                "price": 2299.00,
                "discount_price": 1799.00,
                "image_url": "https://images.unsplash.com/photo-1519741497674-611481863552?w=800&auto=format&fit=crop&q=80",
                "rating": 4.9,
                "is_featured": True
            },
            {
                "name": "Spotify Style Song Wave Photo Frame",
                "category": cat_objs["Acrylic Frames"],
                "occasion": occ_objs["Friendship"],
                "description": "Personalized Spotify code photo frame printed with your favorite song title, artist, and scannable code.",
                "price": 899.00,
                "discount_price": 699.00,
                "image_url": "https://images.unsplash.com/photo-1513519245088-0e12902e5a38?w=800&auto=format&fit=crop&q=80",
                "rating": 4.9,
                "is_featured": True
            },
            {
                "name": "Family Tree Milestone Memory Frame",
                "category": cat_objs["Collage Frames"],
                "occasion": occ_objs["Family"],
                "description": "Celebrate family generations with our multi-photo grid teakwood frame.",
                "price": 1599.00,
                "discount_price": 1299.00,
                "image_url": "https://images.unsplash.com/photo-1582562124811-c09040d0a901?w=800&auto=format&fit=crop&q=80",
                "rating": 4.8,
                "is_featured": False
            },
            {
                "name": "Polaroid Vintage Retro Memory Frame",
                "category": cat_objs["Wooden Frames"],
                "occasion": occ_objs["Friendship"],
                "description": "Classic Polaroid white border style photo frame with handwritten text options.",
                "price": 699.00,
                "discount_price": 499.00,
                "image_url": "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800&auto=format&fit=crop&q=80",
                "rating": 4.7,
                "is_featured": False
            },
            {
                "name": "Royal Gold Carved Ornate Frame",
                "category": cat_objs["Metal Frames"],
                "occasion": occ_objs["Wedding"],
                "description": "Traditional metallic gold ornate frame with intricate filigree pattern.",
                "price": 1999.00,
                "discount_price": 1599.00,
                "image_url": "https://images.unsplash.com/photo-1577083552431-6e5fd01aa342?w=800&auto=format&fit=crop&q=80",
                "rating": 5.0,
                "is_featured": True
            },
        ]

        for p_data in products_data:
            prod, _ = Product.objects.get_or_create(
                name=p_data["name"],
                defaults={
                    "category": p_data["category"],
                    "occasion": p_data["occasion"],
                    "description": p_data["description"],
                    "price": p_data["price"],
                    "discount_price": p_data["discount_price"],
                    "image_url": p_data["image_url"],
                    "rating": p_data["rating"],
                    "is_featured": p_data["is_featured"],
                    "material": mat_objs["Wooden"],
                    "default_size": default_size_obj
                }
            )

            Review.objects.get_or_create(
                product=prod,
                customer_name="Kamalesh M. (Thillai Nagar, Trichy)",
                defaults={
                    "rating": 5,
                    "comment": "Exceptional photo print clarity and frame border finish! Delivered right to our doorstep in Trichy in just 2 days.",
                    "is_verified": True
                }
            )

        # 6. Coupons
        Coupon.objects.get_or_create(
            code="WELCOME10",
            defaults={"discount_percentage": 10, "min_order": 500, "max_discount": 300, "is_active": True}
        )
        Coupon.objects.get_or_create(
            code="TRICHY100",
            defaults={"fixed_discount": 100.00, "min_order": 800, "is_active": True}
        )
        Coupon.objects.get_or_create(
            code="FRZEE15",
            defaults={"discount_percentage": 15, "min_order": 1000, "max_discount": 500, "is_active": True}
        )

        # 7. Sample Order
        sample_order, created = Order.objects.get_or_create(
            order_number="FRZ10245",
            defaults={
                "full_name": "Sathya Priya R.",
                "email": "sathya.p@gmail.com",
                "phone": "9876543210",
                "address": "12, 1st Cross Street, KK Nagar",
                "city": "Tiruchirappalli (Trichy)",
                "state": "Tamil Nadu",
                "pincode": "620021",
                "subtotal": 1199.00,
                "discount_amount": 100.00,
                "shipping_fee": 50.00,
                "total_amount": 1149.00,
                "payment_method": "UPI",
                "payment_status": "Successful",
                "order_status": "Production"
            }
        )
        if created:
            item = OrderItem.objects.create(
                order=sample_order,
                product=Product.objects.first(),
                product_name="Couple Memory Memory Frame",
                frame_size="12 × 18 inch",
                frame_material="Acrylic",
                frame_color="Burgundy Rose",
                quantity=1,
                price=1199.00
            )
            Customization.objects.create(
                order_item=item,
                uploaded_photo_url="https://images.unsplash.com/photo-1518199266791-5375a83190b7?w=800&auto=format&fit=crop&q=80",
                preview_image_url="https://images.unsplash.com/photo-1579783902614-a3fb3927b675?w=800&auto=format&fit=crop&q=80",
                customer_name_text="Kamalesh ❤️",
                text_content="Forever Together",
                date_text="25 September 2026",
                quote_text="Freeze Your Memories.",
                font_family="Playfair Display",
                font_size=28,
                text_color="#7B1E3A",
                special_instructions="Please make sure text is engraved in gold foil.",
                production_status="Production"
            )

        self.stdout.write(self.style.SUCCESS("Database successfully seeded with Frzee / Sathish Frames Trichy data!"))
