from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from markupsafe import escape
from datetime import datetime, timedelta
from . import db
from .models import Client, Procedure, Employee, ProcedureRoom, ProcedureRoomSchedule, HotelRoom, RoomBooking
import html
import re

bp = Blueprint("main", __name__)


class SecurityHelper:
    @staticmethod
    def sanitize_input(input_string):
        """Защита от XSS и HTML injection"""
        if input_string is None:
            return ""

        # Экранирование HTML символов
        sanitized = html.escape(str(input_string))

        # Удаление потенциально опасных конструкций
        dangerous_patterns = [
            r'<script.*?>.*?</script>',
            r'javascript:',
            r'vbscript:',
            r'on\w+=',
            r'expression\s*\(',
            r'url\s*\(',
            r'@import',
            r'<iframe',
            r'<object',
            r'<embed',
            r'<form',
            r'<meta',
            r'<link'
        ]

        for pattern in dangerous_patterns:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)

        return sanitized

    @staticmethod
    def validate_phone(phone):
        """Валидация номера телефона"""
        if not phone:
            return False
        # Российский формат номеров
        pattern = r'^(\+7|8)[\d\-\(\)\s]{10,15}$'
        return bool(re.match(pattern, str(phone).strip()))

    @staticmethod
    def validate_email(email):
        """Валидация email"""
        if not email:
            return True
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, str(email).strip()))

    @staticmethod
    def sanitize_sql_identifier(identifier):
        """Защита от SQL injection для идентификаторов"""
        # Разрешаем только буквы, цифры и подчеркивания
        if re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', str(identifier)):
            return identifier
        raise ValueError("Invalid SQL identifier")

    @staticmethod
    def validate_date(date_string):
        """Валидация даты"""
        try:
            datetime.strptime(date_string, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    @staticmethod
    def validate_datetime(datetime_string):
        """Валидация даты и времени"""
        try:
            datetime.strptime(datetime_string, "%Y-%m-%dT%H:%M")
            return True
        except ValueError:
            return False


class ViewHelper:
    @staticmethod
    def format_currency(amount):
        if amount is None:
            return "0.00 ₽"
        return f"{amount:,.2f} ₽".replace(',', ' ')

    @staticmethod
    def format_date(date_obj):
        if not date_obj:
            return ""
        return date_obj.strftime("%d.%m.%Y")

    @staticmethod
    def format_datetime(datetime_obj):
        if not datetime_obj:
            return ""
        return datetime_obj.strftime("%d.%m.%Y %H:%M")


# ---------- Главная ----------
@bp.route("/")
def index():
    # Статистика для главной страницы
    total_clients = Client.query.count()
    total_employees = Employee.query.count()
    active_bookings = RoomBooking.query.filter(
        RoomBooking.status.in_(['confirmed', 'checked_in'])
    ).count()
    scheduled_procedures = ProcedureRoomSchedule.query.filter(
        ProcedureRoomSchedule.status == 'scheduled'
    ).count()

    return render_template("index.html",
                           total_clients=total_clients,
                           total_employees=total_employees,
                           active_bookings=active_bookings,
                           scheduled_procedures=scheduled_procedures)


# ---------- Клиенты ----------
@bp.route("/clients", methods=["GET", "POST"])
def clients():
    if request.method == "POST":
        try:
            # Защита от XSS и инъекций
            last_name = SecurityHelper.sanitize_input(request.form["last_name"])
            first_name = SecurityHelper.sanitize_input(request.form["first_name"])
            middle_name = SecurityHelper.sanitize_input(request.form.get("middle_name", ""))
            phone = SecurityHelper.sanitize_input(request.form["phone"])
            email = SecurityHelper.sanitize_input(request.form.get("email", ""))
            medical_history = SecurityHelper.sanitize_input(request.form.get("medical_history", ""))
            address = SecurityHelper.sanitize_input(request.form.get("address", ""))
            passport_data = SecurityHelper.sanitize_input(request.form.get("passport_data", ""))

            # Валидация данных
            if not SecurityHelper.validate_phone(phone):
                flash('Неверный формат номера телефона', 'error')
                return redirect(url_for("main.clients"))

            if email and not SecurityHelper.validate_email(email):
                flash('Неверный формат email', 'error')
                return redirect(url_for("main.clients"))

            if not SecurityHelper.validate_date(request.form["birth_date"]):
                flash('Неверный формат даты рождения', 'error')
                return redirect(url_for("main.clients"))

            client = Client(
                last_name=last_name,
                first_name=first_name,
                middle_name=middle_name,
                phone=phone,
                email=email,
                birth_date=datetime.strptime(request.form["birth_date"], "%Y-%m-%d"),
                address=address,
                passport_data=passport_data,
                medical_history=medical_history
            )
            db.session.add(client)
            db.session.commit()
            flash('Клиент успешно добавлен', 'success')
        except Exception as e:
            db.session.rollback()
            flash('Ошибка при добавлении клиента', 'error')
        return redirect(url_for("main.clients"))

    clients = Client.query.all()
    return render_template("clients.html", clients=clients, helper=ViewHelper())


# ---------- Процедуры ----------
@bp.route("/procedures", methods=["GET", "POST"])
def procedures():
    if request.method == "POST":
        try:
            # Защита от XSS и инъекций
            name = SecurityHelper.sanitize_input(request.form["name"])
            description = SecurityHelper.sanitize_input(request.form.get("description", ""))
            category = SecurityHelper.sanitize_input(request.form["category"])
            requirements = SecurityHelper.sanitize_input(request.form.get("requirements", ""))
            room_requirements = SecurityHelper.sanitize_input(request.form.get("room_requirements", ""))

            # Валидация числовых данных
            try:
                duration = int(request.form["duration"])
                cost = float(request.form["cost"])
            except ValueError:
                flash('Неверный формат числовых данных', 'error')
                return redirect(url_for("main.procedures"))

            if duration <= 0 or cost < 0:
                flash('Длительность и стоимость должны быть положительными', 'error')
                return redirect(url_for("main.procedures"))

            procedure = Procedure(
                name=name,
                description=description,
                duration=duration,
                cost=cost,
                category=category,
                requirements=requirements,
                room_requirements=room_requirements
            )
            db.session.add(procedure)
            db.session.commit()
            flash('Процедура успешно добавлена', 'success')
        except Exception as e:
            db.session.rollback()
            flash('Ошибка при добавлении процедуры', 'error')
        return redirect(url_for("main.procedures"))

    procedures = Procedure.query.all()
    return render_template("procedures.html", procedures=procedures, helper=ViewHelper())


# ---------- Персонал ----------
@bp.route("/employees", methods=["GET", "POST"])
def employees():
    if request.method == "POST":
        try:
            # Защита от XSS и инъекций
            last_name = SecurityHelper.sanitize_input(request.form["last_name"])
            first_name = SecurityHelper.sanitize_input(request.form["first_name"])
            middle_name = SecurityHelper.sanitize_input(request.form.get("middle_name", ""))
            address = SecurityHelper.sanitize_input(request.form["address"])
            phone = SecurityHelper.sanitize_input(request.form["phone"])
            position = SecurityHelper.sanitize_input(request.form["position"])
            specialization = SecurityHelper.sanitize_input(request.form.get("specialization", ""))
            schedule = SecurityHelper.sanitize_input(request.form["schedule"])
            qualification = SecurityHelper.sanitize_input(request.form.get("qualification", ""))

            # Валидация данных
            if not SecurityHelper.validate_phone(phone):
                flash('Неверный формат номера телефона', 'error')
                return redirect(url_for("main.employees"))

            if not SecurityHelper.validate_date(request.form["birth_date"]):
                flash('Неверный формат даты рождения', 'error')
                return redirect(url_for("main.employees"))

            # Валидация числовых данных
            try:
                salary = float(request.form["salary"])
                experience = int(request.form["experience"])
            except ValueError:
                flash('Неверный формат числовых данных', 'error')
                return redirect(url_for("main.employees"))

            if salary < 0 or experience < 0:
                flash('Зарплата и стаж должны быть неотрицательными', 'error')
                return redirect(url_for("main.employees"))

            employee = Employee(
                last_name=last_name,
                first_name=first_name,
                middle_name=middle_name,
                birth_date=datetime.strptime(request.form["birth_date"], "%Y-%m-%d"),
                address=address,
                phone=phone,
                position=position,
                specialization=specialization,
                salary=salary,
                experience=experience,
                schedule=schedule,
                qualification=qualification
            )
            db.session.add(employee)
            db.session.commit()
            flash('Сотрудник успешно добавлен', 'success')
        except Exception as e:
            db.session.rollback()
            flash('Ошибка при добавлении сотрудника', 'error')
        return redirect(url_for("main.employees"))

    employees = Employee.query.all()
    return render_template("employees.html", employees=employees, helper=ViewHelper())


# ---------- Процедурные кабинеты ----------
@bp.route("/procedure_rooms", methods=["GET", "POST"])
def procedure_rooms():
    if request.method == "POST":
        try:
            # Защита от XSS и инъекций
            room_number = SecurityHelper.sanitize_input(request.form["room_number"])
            room_type = SecurityHelper.sanitize_input(request.form["room_type"])
            equipment = SecurityHelper.sanitize_input(request.form.get("equipment", ""))

            # Валидация числовых данных
            try:
                capacity = int(request.form.get("capacity", 1))
            except ValueError:
                flash('Неверный формат вместимости', 'error')
                return redirect(url_for("main.procedure_rooms"))

            if capacity <= 0:
                flash('Вместимость должна быть положительной', 'error')
                return redirect(url_for("main.procedure_rooms"))

            room = ProcedureRoom(
                room_number=room_number,
                room_type=room_type,
                equipment=equipment,
                capacity=capacity,
                is_available=bool(request.form.get("is_available", True))
            )
            db.session.add(room)
            db.session.commit()
            flash('Кабинет успешно добавлен', 'success')
        except Exception as e:
            db.session.rollback()
            flash('Ошибка при добавлении кабинета', 'error')
        return redirect(url_for("main.procedure_rooms"))

    rooms = ProcedureRoom.query.all()
    return render_template("procedure_rooms.html", rooms=rooms, helper=ViewHelper())


# ---------- Гостиничные номера ----------
@bp.route("/hotel_rooms", methods=["GET", "POST"])
def hotel_rooms():
    if request.method == "POST":
        try:
            # Защита от XSS и инъекций
            room_number = SecurityHelper.sanitize_input(request.form["room_number"])
            room_type = SecurityHelper.sanitize_input(request.form["room_type"])
            amenities = SecurityHelper.sanitize_input(request.form.get("amenities", ""))

            # Валидация числовых данных
            try:
                capacity = int(request.form["capacity"])
                price_per_night = float(request.form["price_per_night"])
            except ValueError:
                flash('Неверный формат числовых данных', 'error')
                return redirect(url_for("main.hotel_rooms"))

            if capacity <= 0 or price_per_night < 0:
                flash('Вместимость и стоимость должны быть положительными', 'error')
                return redirect(url_for("main.hotel_rooms"))

            room = HotelRoom(
                room_number=room_number,
                room_type=room_type,
                capacity=capacity,
                price_per_night=price_per_night,
                amenities=amenities,
                is_available=bool(request.form.get("is_available", True))
            )
            db.session.add(room)
            db.session.commit()
            flash('Номер успешно добавлен', 'success')
        except Exception as e:
            db.session.rollback()
            flash('Ошибка при добавлении номера', 'error')
        return redirect(url_for("main.hotel_rooms"))

    rooms = HotelRoom.query.all()
    return render_template("hotel_rooms.html", rooms=rooms, helper=ViewHelper())


# ---------- Бронирование номеров ----------
@bp.route("/room_bookings", methods=["GET", "POST"])
def room_bookings():
    if request.method == "POST":
        try:
            # Валидация ID (защита от SQL инъекций)
            client_id = int(request.form["client_id"])
            room_id = int(request.form["room_id"])

            # Валидация дат
            if not SecurityHelper.validate_date(request.form["check_in_date"]):
                flash('Неверный формат даты заезда', 'error')
                return redirect(url_for("main.room_bookings"))

            if not SecurityHelper.validate_date(request.form["check_out_date"]):
                flash('Неверный формат даты выезда', 'error')
                return redirect(url_for("main.room_bookings"))

            booking = RoomBooking(
                client_id=client_id,
                room_id=room_id,
                check_in_date=datetime.strptime(request.form["check_in_date"], "%Y-%m-%d"),
                check_out_date=datetime.strptime(request.form["check_out_date"], "%Y-%m-%d"),
                status=request.form.get("status", "confirmed"),
                special_requests=SecurityHelper.sanitize_input(request.form.get("special_requests", ""))
            )

            # Расчет стоимости
            room = HotelRoom.query.get(room_id)
            if not room:
                flash('Номер не найден', 'error')
                return redirect(url_for("main.room_bookings"))

            duration = (booking.check_out_date - booking.check_in_date).days
            if duration <= 0:
                flash('Дата выезда должна быть позже даты заезда', 'error')
                return redirect(url_for("main.room_bookings"))

            booking.total_cost = room.price_per_night * duration

            db.session.add(booking)
            db.session.commit()
            flash('Бронирование успешно создано', 'success')
        except ValueError:
            flash('Неверный формат данных', 'error')
        except Exception as e:
            db.session.rollback()
            flash('Ошибка при создании бронирования', 'error')
        return redirect(url_for("main.room_bookings"))

    bookings = RoomBooking.query.order_by(RoomBooking.booking_date.desc()).all()
    clients = Client.query.all()
    rooms = HotelRoom.query.filter_by(is_available=True).all()
    return render_template("room_bookings.html",
                           bookings=bookings,
                           clients=clients,
                           rooms=rooms,
                           helper=ViewHelper())


# ---------- Расписание процедур ----------
@bp.route("/procedure_schedule", methods=["GET", "POST"])
def procedure_schedule():
    if request.method == "POST":
        try:
            # Валидация ID
            room_id = int(request.form["room_id"])
            employee_id = int(request.form["employee_id"])
            procedure_id = int(request.form["procedure_id"])
            client_id = int(request.form["client_id"])

            # Валидация дат
            if not SecurityHelper.validate_datetime(request.form["start_time"]):
                flash('Неверный формат времени начала', 'error')
                return redirect(url_for("main.procedure_schedule"))

            if not SecurityHelper.validate_datetime(request.form["end_time"]):
                flash('Неверный формат времени окончания', 'error')
                return redirect(url_for("main.procedure_schedule"))

            schedule = ProcedureRoomSchedule(
                room_id=room_id,
                employee_id=employee_id,
                procedure_id=procedure_id,
                client_id=client_id,
                start_time=datetime.strptime(request.form["start_time"], "%Y-%m-%dT%H:%M"),
                end_time=datetime.strptime(request.form["end_time"], "%Y-%m-%dT%H:%M"),
                status=request.form.get("status", "scheduled")
            )
            db.session.add(schedule)
            db.session.commit()
            flash('Процедура успешно запланирована', 'success')
        except ValueError:
            flash('Неверный формат данных', 'error')
        except Exception as e:
            db.session.rollback()
            flash('Ошибка при планировании процедуры', 'error')
        return redirect(url_for("main.procedure_schedule"))

    schedules = ProcedureRoomSchedule.query.order_by(ProcedureRoomSchedule.start_time).all()
    rooms = ProcedureRoom.query.filter_by(is_available=True).all()
    employees = Employee.query.all()
    procedures_list = Procedure.query.all()
    clients = Client.query.all()

    return render_template("procedure_schedule.html",
                           schedules=schedules,
                           rooms=rooms,
                           employees=employees,
                           procedures=procedures_list,
                           clients=clients,
                           helper=ViewHelper())


# ---------- API для фильтрации сотрудников ----------
@bp.route("/api/employees/filter", methods=["GET"])
def api_filter_employees():
    """API для фильтрации сотрудников без перезагрузки страницы"""
    try:
        # Защита от XSS в параметрах запроса
        search_query = SecurityHelper.sanitize_input(request.args.get('search', ''))
        position_filter = SecurityHelper.sanitize_input(request.args.get('position', ''))
        experience_filter = SecurityHelper.sanitize_input(request.args.get('experience', ''))
        schedule_filter = SecurityHelper.sanitize_input(request.args.get('schedule', ''))
        specialization_filter = SecurityHelper.sanitize_input(request.args.get('specialization', ''))

        employees_query = Employee.query

        if search_query:
            employees_query = employees_query.filter(
                (Employee.last_name.ilike(f'%{search_query}%')) |
                (Employee.first_name.ilike(f'%{search_query}%')) |
                (Employee.middle_name.ilike(f'%{search_query}%'))
            )

        if position_filter:
            employees_query = employees_query.filter(Employee.position == position_filter)

        if experience_filter:
            if experience_filter == 'junior':
                employees_query = employees_query.filter(Employee.experience < 3)
            elif experience_filter == 'middle':
                employees_query = employees_query.filter(Employee.experience.between(3, 8))
            elif experience_filter == 'senior':
                employees_query = employees_query.filter(Employee.experience > 8)

        if schedule_filter:
            employees_query = employees_query.filter(Employee.schedule == schedule_filter)

        if specialization_filter:
            employees_query = employees_query.filter(Employee.specialization.ilike(f'%{specialization_filter}%'))

        employees = employees_query.all()

        employees_data = []
        for emp in employees:
            # Подсчет назначенных процедур на сегодня
            today = datetime.today().date()
            scheduled_procedures_count = ProcedureRoomSchedule.query.filter(
                ProcedureRoomSchedule.employee_id == emp.id,
                ProcedureRoomSchedule.start_time >= datetime.combine(today, datetime.min.time()),
                ProcedureRoomSchedule.start_time < datetime.combine(today + timedelta(days=1), datetime.min.time()),
                ProcedureRoomSchedule.status.in_(['scheduled', 'in_progress'])
            ).count()

            employees_data.append({
                'id': emp.id,
                'full_name': SecurityHelper.sanitize_input(emp.full_name),
                'position': SecurityHelper.sanitize_input(emp.position),
                'specialization': SecurityHelper.sanitize_input(emp.specialization or ''),
                'experience': emp.experience,
                'schedule': SecurityHelper.sanitize_input(emp.schedule),
                'salary': emp.salary,
                'formatted_salary': ViewHelper.format_currency(emp.salary),
                'scheduled_procedures_count': scheduled_procedures_count,
                'availability': 'free' if scheduled_procedures_count <= 5 else 'busy'
            })

        return jsonify({
            'employees': employees_data,
            'count': len(employees_data)
        })

    except Exception as e:
        print(f"Ошибка фильтрации сотрудников: {e}")
        return jsonify({
            'error': 'Произошла ошибка при фильтрации сотрудников',
            'employees': [],
            'count': 0
        }), 500


# ---------- Удаление записей ----------
@bp.route("/delete_booking/<int:booking_id>", methods=["POST"])
def delete_booking(booking_id):
    """Удаление бронирования"""
    try:
        booking = RoomBooking.query.get_or_404(booking_id)
        db.session.delete(booking)
        db.session.commit()
        flash('Бронирование успешно удалено', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Ошибка при удалении бронирования', 'error')
    return redirect(url_for("main.room_bookings"))


@bp.route("/delete_schedule/<int:schedule_id>", methods=["POST"])
def delete_schedule(schedule_id):
    """Удаление записи из расписания"""
    try:
        schedule = ProcedureRoomSchedule.query.get_or_404(schedule_id)
        db.session.delete(schedule)
        db.session.commit()
        flash('Запись из расписания успешно удалена', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Ошибка при удалении записи из расписания', 'error')
    return redirect(url_for("main.procedure_schedule"))


# ---------- Обновление статусов ----------
@bp.route("/update_booking_status/<int:booking_id>", methods=["POST"])
def update_booking_status(booking_id):
    """Обновление статуса бронирования"""
    try:
        booking = RoomBooking.query.get_or_404(booking_id)
        new_status = SecurityHelper.sanitize_input(request.form.get("status"))

        if new_status in ['confirmed', 'checked_in', 'checked_out', 'cancelled']:
            booking.status = new_status
            db.session.commit()
            flash('Статус бронирования обновлен', 'success')
        else:
            flash('Неверный статус', 'error')
    except Exception as e:
        db.session.rollback()
        flash('Ошибка при обновлении статуса', 'error')
    return redirect(url_for("main.room_bookings"))


@bp.route("/update_schedule_status/<int:schedule_id>", methods=["POST"])
def update_schedule_status(schedule_id):
    """Обновление статуса процедуры в расписании"""
    try:
        schedule = ProcedureRoomSchedule.query.get_or_404(schedule_id)
        new_status = SecurityHelper.sanitize_input(request.form.get("status"))

        if new_status in ['scheduled', 'in_progress', 'completed', 'cancelled']:
            schedule.status = new_status
            db.session.commit()
            flash('Статус процедуры обновлен', 'success')
        else:
            flash('Неверный статус', 'error')
    except Exception as e:
        db.session.rollback()
        flash('Ошибка при обновлении статуса', 'error')
    return redirect(url_for("main.procedure_schedule"))


# ---------- Статистика ----------
@bp.route("/statistics")
def statistics():
    """Страница со статистикой"""
    try:
        # Основная статистика
        total_clients = Client.query.count()
        total_employees = Employee.query.count()
        total_procedures = Procedure.query.count()
        total_rooms = HotelRoom.query.count()

        # Активные бронирования
        active_bookings = RoomBooking.query.filter(
            RoomBooking.status.in_(['confirmed', 'checked_in'])
        ).count()

        # Запланированные процедуры
        scheduled_procedures = ProcedureRoomSchedule.query.filter(
            ProcedureRoomSchedule.status == 'scheduled'
        ).count()

        # Доходы
        total_revenue = db.session.query(db.func.sum(RoomBooking.total_cost)).scalar() or 0
        monthly_revenue = db.session.query(db.func.sum(RoomBooking.total_cost)).filter(
            RoomBooking.booking_date >= datetime.now() - timedelta(days=30)
        ).scalar() or 0

        # Популярные процедуры
        popular_procedures = db.session.query(
            Procedure.name,
            db.func.count(ProcedureRoomSchedule.id)
        ).join(ProcedureRoomSchedule).group_by(Procedure.id).order_by(
            db.func.count(ProcedureRoomSchedule.id).desc()).limit(5).all()

        return render_template("statistics.html",
                               total_clients=total_clients,
                               total_employees=total_employees,
                               total_procedures=total_procedures,
                               total_rooms=total_rooms,
                               active_bookings=active_bookings,
                               scheduled_procedures=scheduled_procedures,
                               total_revenue=total_revenue,
                               monthly_revenue=monthly_revenue,
                               popular_procedures=popular_procedures,
                               helper=ViewHelper())

    except Exception as e:
        flash('Ошибка при загрузке статистики', 'error')
        return redirect(url_for("main.index"))