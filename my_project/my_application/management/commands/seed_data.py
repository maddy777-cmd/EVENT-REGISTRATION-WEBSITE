from django.core.management.base import BaseCommand
from django.utils import timezone
from my_application.models import Event, TicketType, Speaker, Schedule, Sponsor, EventFAQ, Registration
import datetime
from decimal import Decimal


class Command(BaseCommand):
    help = 'Seeds the database with realistic events, ticket types, speakers, schedule, FAQs, and sponsors'

    def handle(self, *args, **kwargs):
        self.stdout.write('Clearing existing data...')
        Registration.objects.all().delete()
        TicketType.objects.all().delete()
        Speaker.objects.all().delete()
        Schedule.objects.all().delete()
        EventFAQ.objects.all().delete()
        Sponsor.objects.all().delete()
        Event.objects.all().delete()

        self.stdout.write('Creating events...')
        today = timezone.now().date()

        # Event 1: Global Tech Summit 2026
        event1_date = today + datetime.timedelta(days=45)
        event1 = Event.objects.create(
            title='Global Tech Summit 2026',
            slug='global-tech-summit-2026',
            description=(
                "Join us for the premier tech event of the year, bringing together "
                "industry leaders, developers, and visionaries from around the globe. "
                "Discover the latest breakthroughs in software engineering, cloud computing, "
                "cybersecurity, and advanced tech stacks.\n\n"
                "With over 20 sessions, hands-on labs, and keynotes, this summit provides "
                "excellent opportunities to upskill, network, and exchange ideas with experts."
            ),
            short_description='The premier global technology event focusing on developer growth, cloud technologies, and software engineering.',
            event_date=event1_date,
            start_time=datetime.time(9, 0),
            end_time=datetime.time(17, 0),
            venue_name='San Francisco Innovation Center',
            venue_address='100 Tech Parkway, Suite A',
            venue_city='San Francisco',
            registration_deadline=event1_date - datetime.timedelta(days=2),
            max_attendees=500,
            registration_fee=Decimal('150.00'),
            status='published'
        )

        # Event 2: AI & Robotics Seminar
        event2_date = today + datetime.timedelta(days=75)
        event2 = Event.objects.create(
            title='AI & Robotics Seminar',
            slug='ai-robotics-seminar',
            description=(
                "Explore the frontiers of artificial intelligence, machine learning, and robotics. "
                "This seminar brings together academic scholars, engineers, and leading innovators "
                "to talk about neural networks, computer vision, automated vehicles, and the ethical "
                "considerations of machine autonomy.\n\n"
                "Attendees will participate in live demonstrations, interactive panels, and networking workshops."
            ),
            short_description='A deep dive into neural networks, computer vision, automated vehicles, and mechanical automation.',
            event_date=event2_date,
            start_time=datetime.time(10, 0),
            end_time=datetime.time(16, 30),
            venue_name='Austin Convention Center',
            venue_address='500 East Cesar Chavez Street',
            venue_city='Austin',
            registration_deadline=event2_date - datetime.timedelta(days=3),
            max_attendees=300,
            registration_fee=Decimal('89.00'),
            status='published'
        )

        # Event 3: Creative Design Workshop
        event3_date = today + datetime.timedelta(days=90)
        event3 = Event.objects.create(
            title='Creative Design Workshop',
            slug='creative-design-workshop',
            description=(
                "Unleash your creativity in our hands-on workshop focused on UI/UX, product design, "
                "creative branding, and motion design. Lead by world-renowned designers, this interactive "
                "workshop will help you master design tools, user research techniques, and prototyping.\n\n"
                "Perfect for visual designers, product managers, and frontend developers looking to sharpen "
                "their design aesthetic."
            ),
            short_description='A hands-on workshop for UI/UX designers, product teams, and developers focusing on modern design aesthetics.',
            event_date=event3_date,
            start_time=datetime.time(13, 0),
            end_time=datetime.time(18, 0),
            venue_name='Brooklyn Creative Studio',
            venue_address='88 Fashion Avenue, 4th Floor',
            venue_city='Brooklyn',
            registration_deadline=event3_date - datetime.timedelta(days=5),
            max_attendees=100,
            registration_fee=Decimal('49.00'),
            status='published'
        )

        self.stdout.write('Creating ticket types...')
        # Tickets for Event 1
        TicketType.objects.create(event=event1, name='Regular Pass', ticket_type='regular', price=Decimal('150.00'), quantity_available=400, is_active=True)
        TicketType.objects.create(event=event1, name='VIP Experience', ticket_type='vip', price=Decimal('350.00'), quantity_available=50, is_active=True)
        TicketType.objects.create(event=event1, name='Student Pass', ticket_type='student', price=Decimal('50.00'), quantity_available=50, is_active=True)

        # Tickets for Event 2
        TicketType.objects.create(event=event2, name='General Admission', ticket_type='regular', price=Decimal('89.00'), quantity_available=250, is_active=True)
        TicketType.objects.create(event=event2, name='VIP Pass', ticket_type='vip', price=Decimal('199.00'), quantity_available=50, is_active=True)

        # Tickets for Event 3
        TicketType.objects.create(event=event3, name='Standard Workshop Entry', ticket_type='regular', price=Decimal('49.00'), quantity_available=80, is_active=True)
        TicketType.objects.create(event=event3, name='Early Bird Entry', ticket_type='early_bird', price=Decimal('29.00'), quantity_available=20, is_active=True)

        self.stdout.write('Creating speakers...')
        # Speakers for Event 1
        s1 = Speaker.objects.create(
            event=event1, name='Dr. Elena Rostova', title='Head of AI & Research', company='TechGlobal Corp',
            bio='Elena is a veteran AI researcher specializing in deep learning, NLP, and cloud architectures. She has published over 40 academic papers.',
            email='elena.rostova@techglobal.com', is_featured=True, order=1
        )
        s2 = Speaker.objects.create(
            event=event1, name='Marcus Aurelius', title='VP of Engineering', company='CloudScale Solutions',
            bio='Marcus manages scalable backend services and microservices systems. He is an advocate of Clean Code architectures and distributed databases.',
            email='marcus.aurelius@cloudscale.com', is_featured=False, order=2
        )

        # Speakers for Event 2
        s3 = Speaker.objects.create(
            event=event2, name='Prof. Arthur Pendelton', title='Robotics Lead Scientist', company='University of Robotics',
            bio='Arthur has spent the last 20 years researching humanoid robotics and automated guidance navigation control systems.',
            email='apendelton@robotics-university.edu', is_featured=True, order=1
        )
        s4 = Speaker.objects.create(
            event=event2, name='Sophia Sterling', title='Senior Computer Vision Engineer', company='NeuralSight Inc',
            bio='Sophia specializes in edge computing applications of object detection, image classification, and autonomous drone navigation systems.',
            email='ssterling@neuralsight.io', is_featured=False, order=2
        )

        # Speakers for Event 3
        s5 = Speaker.objects.create(
            event=event3, name='Jessica Miller', title='Creative Director & Founder', company='Stardust Design Agency',
            bio='Jessica is a design strategist who has crafted brand experiences for Fortune 500 companies. She advocates for accessible, user-first design systems.',
            email='jmiller@stardust-design.agency', is_featured=True, order=1
        )

        self.stdout.write('Creating schedules...')
        # Schedule Event 1
        Schedule.objects.create(
            event=event1, title='Keynote: Future of Cloud Engineering', description='Opening keynote address looking ahead at the next decade of scalable web platforms.',
            speaker=s1, date=event1_date, start_time=datetime.time(9, 0), end_time=datetime.time(10, 30), location='Grand Ballroom', session_type='keynote', order=1
        )
        Schedule.objects.create(
            event=event1, title='Coffee & Networking Break', description='Meet other attendees and grab a beverage.',
            date=event1_date, start_time=datetime.time(10, 30), end_time=datetime.time(11, 0), location='Foyer Area', session_type='break', order=2
        )
        Schedule.objects.create(
            event=event1, title='Workshop: Deploying Distributed Microservices', description='A hands-on technical workshop on configuring global load balancers and container networks.',
            speaker=s2, date=event1_date, start_time=datetime.time(11, 0), end_time=datetime.time(12, 30), location='Lab Room B', session_type='workshop', order=3
        )

        # Schedule Event 2
        Schedule.objects.create(
            event=event2, title='Keynote: Ethics in AI Autonomy', description='Opening lecture looking at societal, regulatory, and ethical questions around AI systems.',
            speaker=s3, date=event2_date, start_time=datetime.time(10, 0), end_time=datetime.time(11, 30), location='Main Auditorium', session_type='keynote', order=1
        )
        Schedule.objects.create(
            event=event2, title='Panel: Future of Autonomous Vehicles', description='Interactive discussion on software development and testing cycles of computer vision algorithms in driverless cars.',
            speaker=s4, date=event2_date, start_time=datetime.time(13, 0), end_time=datetime.time(14, 30), location='Panel Stage', session_type='panel', order=2
        )

        # Schedule Event 3
        Schedule.objects.create(
            event=event3, title='Workshop: UI/UX Masterclass', description='Design sprint involving typography selection, color mapping, layout grids, and interactive prototyping.',
            speaker=s5, date=event3_date, start_time=datetime.time(13, 0), end_time=datetime.time(16, 0), location='Design Lab 4', session_type='workshop', order=1
        )

        self.stdout.write('Creating FAQs...')
        # FAQs Event 1
        EventFAQ.objects.create(event=event1, question='Is lunch provided?', answer='Yes, a full buffet lunch with vegan and gluten-free options is included in all passes.', order=1)
        EventFAQ.objects.create(event=event1, question='What should I bring to the workshop?', answer='Please bring a laptop with a modern web browser and Docker pre-installed.', order=2)

        # FAQs Event 2
        EventFAQ.objects.create(event=event2, question='Will the seminar sessions be recorded?', answer='Yes, all sessions will be recorded and shared with registered attendees within 48 hours after the event.', order=1)

        # FAQs Event 3
        EventFAQ.objects.create(event=event3, question='Do I need to be an expert in Figma?', answer='No, this workshop is open to designers and developers of all skill levels.', order=1)

        self.stdout.write('Creating sponsors...')
        Sponsor.objects.create(name='AeroCloud Corp', website='https://aerocloud-example.com', sponsor_level='platinum', order=1, is_active=True)
        Sponsor.objects.create(name='NeuralDynamics Labs', website='https://neuraldynamics-example.com', sponsor_level='gold', order=2, is_active=True)
        Sponsor.objects.create(name='DevFlow IDE', website='https://devflow-example.com', sponsor_level='silver', order=3, is_active=True)

        self.stdout.write('Creating a few test registrations...')
        # Register a few test accounts to make stats populated
        ticket_e1 = TicketType.objects.filter(event=event1).first()
        r1 = Registration.objects.create(
            event=event1, ticket_type=ticket_e1, first_name='John', last_name='Doe',
            email='john.doe@example.com', phone='+1 (555) 987-6543', organization='Acme Corp',
            job_title='Software Engineer', status='confirmed', payment_status='paid',
            payment_amount=ticket_e1.price, payment_method='credit_card', transaction_id='TXN982348234'
        )
        r1.generate_qr_code()

        r2 = Registration.objects.create(
            event=event1, ticket_type=ticket_e1, first_name='Jane', last_name='Smith',
            email='jane.smith@example.com', phone='+1 (555) 123-4567', organization='Cyberdyne Systems',
            job_title='DevOps Engineer', status='confirmed', payment_status='paid',
            payment_amount=ticket_e1.price, payment_method='credit_card', transaction_id='TXN123485743'
        )
        r2.generate_qr_code()

        ticket_e2 = TicketType.objects.filter(event=event2).first()
        r3 = Registration.objects.create(
            event=event2, ticket_type=ticket_e2, first_name='Alice', last_name='Johnson',
            email='alice.j@example.com', phone='+1 (555) 555-0199', organization='Robotic Labs LLC',
            job_title='Research Assistant', status='pending', payment_status='pending',
            payment_amount=ticket_e2.price
        )
        r3.generate_qr_code()

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
