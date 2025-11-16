from datetime import datetime
from . import db


# Таблица для связи многие-ко-многим между процедурами и клиентами
procedure_clients = db.Table('procedure_clients',
    db.Column('procedure_id', db.Integer, db.ForeignKey('procedure.id'), primary_key=True),
    db.Column('client_id', db.Integer, db.ForeignKey('client.id'), primary_key=True),
    db.Column('appointment_date', db.DateTime, default=datetime.utcnow),
    db.Column('room_id', db.Integer, db.ForeignKey('procedure_room.id'))
)


class Client(db.Model):
    __tablename__ = 'client'

    id = db.Column(db.Integer, primary_key=True)
    last_name = db.Column(db.String(64), nullable=False)
    first_name = db.Column(db.String(64), nullable=False)
    middle_name = db.Column(db.String(64))
    phone = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120))
    birth_date = db.Column(db.Date, nullable=False)
    address = db.Column(db.String(200))
    passport_data = db.Column(db.String(100))
    medical_history = db.Column(db.Text)
    room_bookings = db.relationship('RoomBooking', backref='client', lazy=True)
    procedures = db.relationship('Procedure', secondary=procedure_clients,
                                backref=db.backref('clients', lazy=True))

    def __repr__(self):
        return f'<Client {self.last_name} {self.first_name}>'

    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name} {self.middle_name or ''}".strip()

    @property
    def age(self):
        today = datetime.today()
        return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))


class Procedure(db.Model):
    __tablename__ = 'procedure'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    duration = db.Column(db.Integer, nullable=False)  # в минутах
    cost = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # массаж, физиотерапия, и т.д.
    requirements = db.Column(db.Text)  # медицинские показания
    room_requirements = db.Column(db.String(100))  # требования к кабинету

    def __repr__(self):
        return f'<Procedure {self.name}>'

    @property
    def formatted_duration(self):
        hours = self.duration // 60
        minutes = self.duration % 60
        if hours > 0:
            return f"{hours}ч {minutes}мин"
        return f"{minutes}мин"


class Employee(db.Model):
    __tablename__ = 'employee'

    id = db.Column(db.Integer, primary_key=True)
    last_name = db.Column(db.String(64), nullable=False)
    first_name = db.Column(db.String(64), nullable=False)
    middle_name = db.Column(db.String(64))
    birth_date = db.Column(db.Date, nullable=False)
    address = db.Column(db.String(128), nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    position = db.Column(db.String(64), nullable=False)  # врач, медсестра, администратор
    specialization = db.Column(db.String(100))  # специализация для врачей
    salary = db.Column(db.Float, nullable=False)
    experience = db.Column(db.Integer, nullable=False)
    schedule = db.Column(db.String(64), nullable=False)  # график работы
    qualification = db.Column(db.String(100))  # квалификация
    room_assignments = db.relationship('ProcedureRoomSchedule', backref='employee', lazy=True)

    def __repr__(self):
        return f'<Employee {self.last_name} {self.first_name}>'

    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name} {self.middle_name or ''}".strip()


class ProcedureRoom(db.Model):
    __tablename__ = 'procedure_room'

    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(20), nullable=False, unique=True)
    room_type = db.Column(db.String(50), nullable=False)  # массажный, физиотерапевтический, и т.д.
    equipment = db.Column(db.Text)  # оборудование в кабинете
    capacity = db.Column(db.Integer, default=1)  # вместимость
    is_available = db.Column(db.Boolean, default=True)
    schedules = db.relationship('ProcedureRoomSchedule', backref='room', lazy=True)

    def __repr__(self):
        return f'<ProcedureRoom {self.room_number}>'


class ProcedureRoomSchedule(db.Model):
    __tablename__ = 'procedure_room_schedule'

    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('procedure_room.id'), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    procedure_id = db.Column(db.Integer, db.ForeignKey('procedure.id'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'))
    status = db.Column(db.String(20), default='scheduled')  # scheduled, in_progress, completed, cancelled

    procedure = db.relationship('Procedure', backref='schedules')

    def __repr__(self):
        return f'<ProcedureRoomSchedule {self.id}>'


class HotelRoom(db.Model):
    __tablename__ = 'hotel_room'

    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(10), nullable=False, unique=True)
    room_type = db.Column(db.String(50), nullable=False)  # single, double, suite, etc.
    capacity = db.Column(db.Integer, nullable=False)
    price_per_night = db.Column(db.Float, nullable=False)
    amenities = db.Column(db.Text)  # удобства
    is_available = db.Column(db.Boolean, default=True)
    bookings = db.relationship('RoomBooking', backref='room', lazy=True)

    def __repr__(self):
        return f'<HotelRoom {self.room_number}>'


class RoomBooking(db.Model):
    __tablename__ = 'room_booking'

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('hotel_room.id'), nullable=False)
    check_in_date = db.Column(db.Date, nullable=False)
    check_out_date = db.Column(db.Date, nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='confirmed')  # confirmed, checked_in, checked_out, cancelled
    total_cost = db.Column(db.Float)
    special_requests = db.Column(db.Text)

    def __repr__(self):
        return f'<RoomBooking {self.id}>'

    @property
    def duration_days(self):
        return (self.check_out_date - self.check_in_date).days

    @property
    def is_active(self):
        today = datetime.today().date()
        return self.check_in_date <= today <= self.check_out_date and self.status in ['confirmed', 'checked_in']