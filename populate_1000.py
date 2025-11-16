from sanatorium_app import create_app, db
from sanatorium_app.models import Client, Procedure, Employee, ProcedureRoom, HotelRoom, RoomBooking, \
    ProcedureRoomSchedule
from datetime import datetime, timedelta
import random
import string
from sqlalchemy import text

app = create_app()

# Глобальные множества для отслеживания уникальных значений
used_phones = set()
used_employee_phones = set()


def generate_unique_phone():
    """Генерация уникального номера телефона"""
    while True:
        phone = f"+79{random.randint(100000000, 999999999)}"
        if phone not in used_phones:
            used_phones.add(phone)
            return phone


def generate_unique_employee_phone():
    """Генерация уникального номера телефона для сотрудника"""
    while True:
        phone = f"+79{random.randint(100000000, 999999999)}"
        if phone not in used_employee_phones and phone not in used_phones:
            used_employee_phones.add(phone)
            return phone


def generate_name(prefix, i):
    """Генерация имени с русскими фамилиями"""
    last_names = ["Иванов", "Петров", "Сидоров", "Кузнецов", "Смирнов", "Попов", "Васильев", "Соколов", "Михайлов",
                  "Новиков", "Федоров", "Морозов", "Волков", "Алексеев", "Лебедев", "Семенов", "Егоров", "Павлов",
                  "Козлов", "Степанов"]
    first_names_male = ["Александр", "Дмитрий", "Максим", "Сергей", "Андрей", "Алексей", "Артем", "Илья", "Кирилл",
                        "Михаил",
                        "Никита", "Матвей", "Роман", "Егор", "Георгий", "Владимир", "Павел", "Константин", "Тимофей",
                        "Вячеслав"]
    first_names_female = ["Анна", "Мария", "Елена", "Ольга", "Наталья", "Ирина", "Светлана", "Татьяна", "Екатерина",
                          "Юлия",
                          "Анастасия", "Дарья", "Виктория", "Ксения", "Людмила", "Галина", "Валентина", "Любовь",
                          "Надежда", "Маргарита"]
    middle_names_male = ["Александрович", "Дмитриевич", "Сергеевич", "Андреевич", "Алексеевич", "Игоревич", "Олегович",
                         "Владимирович", "Николаевич", "Викторович", "Юрьевич", "Борисович", "Геннадьевич",
                         "Евгеньевич", "Валентинович"]
    middle_names_female = ["Александровна", "Дмитриевна", "Сергеевна", "Андреевна", "Алексеевна", "Игоревна",
                           "Олеговна",
                           "Владимировна", "Николаевна", "Викторовна", "Юрьевна", "Борисовна", "Геннадьевна",
                           "Евгеньевна", "Валентиновна"]

    is_male = random.choice([True, False])

    if is_male:
        return {
            'last_name': f"{random.choice(last_names)}",
            'first_name': f"{random.choice(first_names_male)}",
            'middle_name': f"{random.choice(middle_names_male)}"
        }
    else:
        return {
            'last_name': f"{random.choice(last_names)}а",
            'first_name': f"{random.choice(first_names_female)}",
            'middle_name': f"{random.choice(middle_names_female)}"
        }


def populate_1000_records():
    with app.app_context():
        print("🔄 Начинаем заполнение базы данных 1000 записями в каждой таблице...")

        # Очищаем существующие данные
        print("🧹 Очищаем старые данные...")
        try:
            # Очищаем все таблицы в правильном порядке (из-за foreign keys)
            db.session.query(ProcedureRoomSchedule).delete()
            db.session.query(RoomBooking).delete()
            db.session.query(ProcedureRoom).delete()
            db.session.query(HotelRoom).delete()
            db.session.query(Employee).delete()
            db.session.query(Procedure).delete()
            db.session.query(Client).delete()
            db.session.commit()
            print("✅ Старые данные удалены")
        except Exception as e:
            db.session.rollback()
            print(f"⚠️ Ошибка при удалении старых данных: {e}")
            print("Продолжаем заполнение...")

        # Данные для генерации
        procedures_data = [
            {"name": "Лечебный массаж", "category": "Массаж", "duration": 60, "cost": 1500},
            {"name": "Грязелечение", "category": "Физиотерапия", "duration": 45, "cost": 2000},
            {"name": "Ингаляция", "category": "Физиотерапия", "duration": 30, "cost": 800},
            {"name": "Гидромассаж", "category": "Водные процедуры", "duration": 40, "cost": 2500},
            {"name": "Ароматерапия", "category": "Фитотерапия", "duration": 50, "cost": 1200},
            {"name": "Электрофорез", "category": "Физиотерапия", "duration": 35, "cost": 1100},
            {"name": "УВЧ-терапия", "category": "Физиотерапия", "duration": 25, "cost": 900},
            {"name": "Лазеротерапия", "category": "Физиотерапия", "duration": 30, "cost": 1300},
            {"name": "Магнитотерапия", "category": "Физиотерапия", "duration": 40, "cost": 1000},
            {"name": "Парафинотерапия", "category": "Физиотерапия", "duration": 50, "cost": 1400}
        ]

        positions = ["Врач-физиотерапевт", "Медсестра по массажу", "Врач-реабилитолог", "Медсестра процедурной",
                     "Врач ЛФК", "Медсестра по физиотерапии", "Массажист", "Инструктор ЛФК", "Врач-рефлексотерапевт",
                     "Медсестра по реабилитации", "Старшая медсестра", "Врач-диетолог"]

        specializations = ["Физиотерапия", "Массаж", "Реабилитация", "ЛФК", "Рефлексотерапия", "Диетология",
                           "Гидротерапия", "Бальнеотерапия", "Кинезиотерапия", "Мануальная терапия"]

        room_types = ["Массажный", "Физиотерапевтический", "Водный", "Ингаляционный", "ЛФК", "Релаксационный",
                      "Грязелечебный", "Светолечебный", "Электролечебный", "Теплолечебный"]

        hotel_room_types = ["Стандарт одноместный", "Стандарт двухместный", "Улучшенный", "Люкс", "Полулюкс",
                            "Апартаменты", "Сьют", "Семейный", "Бизнес-класс", "Премиум"]

        # -------- Клиенты (1000) --------
        print("👥 Создаем 1000 клиентов...")
        clients = []
        for i in range(1000):
            name_data = generate_name("Client", i)
            birth_date = datetime(1950, 1, 1) + timedelta(days=random.randint(0, 20000))

            client = Client(
                last_name=name_data['last_name'],
                first_name=name_data['first_name'],
                middle_name=name_data['middle_name'],
                phone=generate_unique_phone(),
                email=f"{name_data['last_name'].lower()}{i}@mail.ru",
                birth_date=birth_date.date(),
                address=f"г. Москва, ул. {random.choice(['Ленина', 'Пушкина', 'Гагарина', 'Советская', 'Мира'])}, д. {random.randint(1, 200)}",
                passport_data=f"{random.randint(4500, 4600)} {random.randint(100000, 999999)}",
                medical_history=random.choice(["Гипертония", "Остеохондроз", "Артрит", "Вегетососудистая дистония",
                                               "Сколиоз", "Бронхит", "Гастрит", "Невроз", "Мигрень", "Бессонница"])
            )
            clients.append(client)
            if i % 100 == 0 and i > 0:
                db.session.bulk_save_objects(clients)
                clients = []
                print(f"   Создано {i} клиентов")

        if clients:
            db.session.bulk_save_objects(clients)
        db.session.commit()
        print("✅ 1000 клиентов создано")

        # -------- Процедуры (1000) --------
        print("🏥 Создаем 1000 процедур...")
        procedures = []
        for i in range(1000):
            base_procedure = random.choice(procedures_data)
            procedure = Procedure(
                name=f"{base_procedure['name']} {random.choice(['классический', 'расслабляющий', 'оздоровительный', 'лечебный', 'профилактический'])}",
                description=f"{base_procedure['name']} - профессиональная процедура для улучшения здоровья",
                duration=base_procedure['duration'] + random.randint(-10, 10),
                cost=base_procedure['cost'] + random.randint(-200, 200),
                category=base_procedure['category'],
                requirements=random.choice(["Мышечное напряжение", "Заболевания ОДА", "Стресс", "Нарушение сна",
                                            "Хроническая усталость", "Реабилитация", "Профилактика"]),
                room_requirements=random.choice(["Стандартный кабинет", "Специализированное оборудование",
                                                 "Хорошая вентиляция", "Температурный контроль"])
            )
            procedures.append(procedure)
            if i % 100 == 0 and i > 0:
                db.session.bulk_save_objects(procedures)
                procedures = []
                print(f"   Создано {i} процедур")

        if procedures:
            db.session.bulk_save_objects(procedures)
        db.session.commit()
        print("✅ 1000 процедур создано")

        # -------- Сотрудники (1000) --------
        print("👨‍💼 Создаем 1000 сотрудников...")
        employees = []
        for i in range(1000):
            name_data = generate_name("Employee", i)
            birth_date = datetime(1970, 1, 1) + timedelta(days=random.randint(0, 15000))

            emp = Employee(
                last_name=name_data['last_name'],
                first_name=name_data['first_name'],
                middle_name=name_data['middle_name'],
                birth_date=birth_date.date(),
                address=f"г. Москва, ул. {random.choice(['Центральная', 'Молодежная', 'Школьная', 'Садовая', 'Набережная'])}, д. {random.randint(1, 150)}",
                phone=generate_unique_employee_phone(),
                position=random.choice(positions),
                specialization=random.choice(specializations),
                salary=random.randint(40000, 120000),
                experience=random.randint(1, 35),
                schedule=random.choice(["5/2", "2/2", "сменный", "гибкий", "вахтовый"]),
                qualification=random.choice(["Высшая категория", "Первая категория", "Вторая категория", "Специалист"])
            )
            employees.append(emp)
            if i % 100 == 0 and i > 0:
                db.session.bulk_save_objects(employees)
                employees = []
                print(f"   Создано {i} сотрудников")

        if employees:
            db.session.bulk_save_objects(employees)
        db.session.commit()
        print("✅ 1000 сотрудников создано")

        # -------- Процедурные кабинеты (1000) --------
        print("🚪 Создаем 1000 процедурных кабинетов...")
        procedure_rooms = []
        for i in range(1000):
            room = ProcedureRoom(
                room_number=f"{random.randint(1, 5)}{str(i).zfill(3)}",
                room_type=random.choice(room_types),
                equipment=random.choice(["Стандартное оборудование", "Специализированная аппаратура",
                                         "Массажные кушетки", "Физиотерапевтические аппараты"]),
                capacity=random.randint(1, 3),
                is_available=random.choice([True, True, True, False])  # 75% доступны
            )
            procedure_rooms.append(room)
            if i % 100 == 0 and i > 0:
                db.session.bulk_save_objects(procedure_rooms)
                procedure_rooms = []
                print(f"   Создано {i} процедурных кабинетов")

        if procedure_rooms:
            db.session.bulk_save_objects(procedure_rooms)
        db.session.commit()
        print("✅ 1000 процедурных кабинетов создано")

        # -------- Гостиничные номера (1000) --------
        print("🏨 Создаем 1000 гостиничных номеров...")
        hotel_rooms = []
        for i in range(1000):
            room = HotelRoom(
                room_number=f"{random.randint(2, 5)}{str(i).zfill(3)}",
                room_type=random.choice(hotel_room_types),
                capacity=random.randint(1, 4),
                price_per_night=random.randint(2000, 15000),
                amenities=random.choice(["Кондиционер, TV, Wi-Fi", "Кондиционер, TV, Wi-Fi, мини-бар",
                                         "Кондиционер, TV, Wi-Fi, сейф", "Кондиционер, TV, Wi-Fi, холодильник",
                                         "Кондиционер, TV, Wi-Fi, мини-бар, сейф, балкон"]),
                is_available=random.choice([True, True, False])  # 66% доступны
            )
            hotel_rooms.append(room)
            if i % 100 == 0 and i > 0:
                db.session.bulk_save_objects(hotel_rooms)
                hotel_rooms = []
                print(f"   Создано {i} гостиничных номеров")

        if hotel_rooms:
            db.session.bulk_save_objects(hotel_rooms)
        db.session.commit()
        print("✅ 1000 гостиничных номеров создано")

        # -------- Бронирования номеров (1000) --------
        print("📅 Создаем 1000 бронирований...")
        all_clients = Client.query.all()
        all_hotel_rooms = HotelRoom.query.all()

        bookings = []
        for i in range(1000):
            client = random.choice(all_clients)
            room = random.choice(all_hotel_rooms)

            check_in = datetime.now() - timedelta(days=random.randint(1, 365))
            check_out = check_in + timedelta(days=random.randint(1, 30))
            duration = (check_out - check_in).days

            booking = RoomBooking(
                client_id=client.id,
                room_id=room.id,
                check_in_date=check_in.date(),
                check_out_date=check_out.date(),
                status=random.choice(["confirmed", "checked_in", "checked_out", "cancelled"]),
                total_cost=room.price_per_night * duration,
                special_requests=random.choice([None, "Требуется детская кроватка", "Аллергия на пуховые подушки",
                                                "Требуется тихий номер", "Поздний заезд"])
            )
            bookings.append(booking)
            if i % 100 == 0 and i > 0:
                db.session.bulk_save_objects(bookings)
                bookings = []
                print(f"   Создано {i} бронирований")

        if bookings:
            db.session.bulk_save_objects(bookings)
        db.session.commit()
        print("✅ 1000 бронирований создано")

        # -------- Расписание процедур (1000) --------
        print("📋 Создаем 1000 записей в расписании...")
        all_employees = Employee.query.all()
        all_procedures = Procedure.query.all()
        all_procedure_rooms = ProcedureRoom.query.all()

        schedules = []
        for i in range(1000):
            start_time = datetime.now() + timedelta(days=random.randint(-30, 30), hours=random.randint(8, 18))
            end_time = start_time + timedelta(minutes=random.randint(30, 120))

            schedule = ProcedureRoomSchedule(
                room_id=random.choice(all_procedure_rooms).id,
                employee_id=random.choice(all_employees).id,
                procedure_id=random.choice(all_procedures).id,
                client_id=random.choice(all_clients).id,
                start_time=start_time,
                end_time=end_time,
                status=random.choice(["scheduled", "in_progress", "completed", "cancelled"])
            )
            schedules.append(schedule)
            if i % 100 == 0 and i > 0:
                db.session.bulk_save_objects(schedules)
                schedules = []
                print(f"   Создано {i} записей в расписании")

        if schedules:
            db.session.bulk_save_objects(schedules)
        db.session.commit()
        print("✅ 1000 записей в расписании создано")

        # -------- Финальная статистика --------
        print("\n🎉 База данных успешно заполнена 1000 записями в каждой таблице!")
        print("📊 Финальная статистика:")
        print(f"   👥 Клиенты: {Client.query.count()} записей")
        print(f"   🏥 Процедуры: {Procedure.query.count()} записей")
        print(f"   👨‍⚕️ Сотрудники: {Employee.query.count()} записей")
        print(f"   🚪 Процедурные кабинеты: {ProcedureRoom.query.count()} записей")
        print(f"   🏨 Гостиничные номера: {HotelRoom.query.count()} записей")
        print(f"   📅 Бронирования: {RoomBooking.query.count()} записей")
        print(f"   📋 Расписание процедур: {ProcedureRoomSchedule.query.count()} записей")

        # Дополнительная статистика
        print(f"\n📈 Дополнительная статистика:")
        active_bookings = RoomBooking.query.filter(RoomBooking.status.in_(['confirmed', 'checked_in'])).count()
        scheduled_procedures = ProcedureRoomSchedule.query.filter(ProcedureRoomSchedule.status == 'scheduled').count()
        print(f"   Активных бронирований: {active_bookings}")
        print(f"   Запланированных процедур: {scheduled_procedures}")

        # Статистика по сотрудникам
        print(f"\n👨‍⚕️ Статистика по сотрудникам:")
        for position in positions[:3]:  # Покажем для первых 3 должностей
            count = Employee.query.filter_by(position=position).count()
            if count > 0:
                avg_salary = db.session.query(db.func.avg(Employee.salary)).filter_by(position=position).scalar()
                print(f"   {position}: {count} чел., средняя з/п: {avg_salary:,.0f} ₽")

        print("\n✨ Заполнение базы данных завершено успешно!")


if __name__ == "__main__":
    populate_1000_records()