import os
import sqlite3
from datetime import datetime
from sanatorium_app import create_app, db
from sanatorium_app.models import Client, Procedure, Employee, ProcedureRoom, HotelRoom


def reset_database():
    print("🔄 Пересоздание базы данных санаторного комплекса...")

    app = create_app()

    with app.app_context():
        # Удаляем старую базу если существует
        db_path = 'sanatorium.db'
        if os.path.exists(db_path):
            os.remove(db_path)
            print("🗑️ Удалена старая база данных")

        # Создаем все таблицы
        db.create_all()
        print("✅ Все таблицы созданы!")

        # Проверяем созданные таблицы
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        conn.close()

        print("📊 Созданные таблицы:")
        for table in tables:
            print(f"   - {table[0]}")

        # Добавляем тестовые данные
        add_test_data()
        print("🎉 База данных санаторного комплекса готова к использованию!")


def add_test_data():
    """Добавляем тестовые данные для санатория"""
    try:
        # Добавляем тестовых клиентов
        clients = [
            Client(
                last_name="Иванов",
                first_name="Иван",
                middle_name="Иванович",
                phone="+79123456789",
                email="ivanov@mail.ru",
                birth_date=datetime(1980, 5, 15).date(),
                address="Москва, ул. Ленина, 10",
                passport_data="4510 123456",
                medical_history="Гипертония, остеохондроз"
            ),
            Client(
                last_name="Петрова",
                first_name="Мария",
                middle_name="Сергеевна",
                phone="+79123456780",
                email="petrova@mail.ru",
                birth_date=datetime(1975, 8, 20).date(),
                address="Москва, ул. Пушкина, 25",
                passport_data="4510 654321",
                medical_history="Артрит, вегетососудистая дистония"
            ),
            Client(
                last_name="Сидоров",
                first_name="Алексей",
                middle_name="Владимирович",
                phone="+79123456781",
                email="sidorov@mail.ru",
                birth_date=datetime(1988, 3, 10).date(),
                address="Москва, ул. Мира, 15",
                passport_data="4510 789012",
                medical_history="Сколиоз, головные боли напряжения"
            )
        ]

        # Добавляем процедуры
        procedures = [
            Procedure(
                name="Лечебный массаж",
                description="Общий оздоровительный массаж всего тела",
                duration=60,
                cost=1500.0,
                category="Массаж",
                requirements="Мышечные напряжения, остеохондроз",
                room_requirements="Массажный кабинет"
            ),
            Procedure(
                name="Грязелечение",
                description="Лечебные грязевые аппликации",
                duration=45,
                cost=2000.0,
                category="Физиотерапия",
                requirements="Заболевания опорно-двигательного аппарата",
                room_requirements="Процедурный кабинет с ванной"
            ),
            Procedure(
                name="Ингаляция",
                description="Лечебные ингаляции с травами",
                duration=30,
                cost=800.0,
                category="Физиотерапия",
                requirements="Заболевания дыхательных путей",
                room_requirements="Ингаляционный кабинет"
            ),
            Procedure(
                name="Гидромассаж",
                description="Водный массаж в джакузи",
                duration=40,
                cost=2500.0,
                category="Водные процедуры",
                requirements="Мышечное напряжение, стресс",
                room_requirements="Кабинет с джакузи"
            ),
            Procedure(
                name="Ароматерапия",
                description="Лечение эфирными маслами",
                duration=50,
                cost=1200.0,
                category="Фитотерапия",
                requirements="Бессонница, нервное напряжение",
                room_requirements="Кабинет с вентиляцией"
            )
        ]

        # Добавляем сотрудников
        employees = [
            Employee(
                last_name="Смирнов",
                first_name="Алексей",
                middle_name="Петрович",
                birth_date=datetime(1985, 3, 10).date(),
                address="Москва, ул. Садовая, 15",
                phone="+79123456791",
                position="Врач-физиотерапевт",
                specialization="Физиотерапия, реабилитация",
                salary=80000.0,
                experience=12,
                schedule="5/2",
                qualification="Высшая категория"
            ),
            Employee(
                last_name="Козлова",
                first_name="Ольга",
                middle_name="Владимировна",
                birth_date=datetime(1990, 7, 22).date(),
                address="Москва, ул. Лесная, 8",
                phone="+79123456792",
                position="Медсестра по массажу",
                specialization="Лечебный массаж",
                salary=50000.0,
                experience=8,
                schedule="2/2",
                qualification="Первая категория"
            ),
            Employee(
                last_name="Васильев",
                first_name="Дмитрий",
                middle_name="Александрович",
                birth_date=datetime(1988, 11, 5).date(),
                address="Москва, ул. Центральная, 33",
                phone="+79123456793",
                position="Врач-реабилитолог",
                specialization="Реабилитация, ЛФК",
                salary=85000.0,
                experience=10,
                schedule="5/2",
                qualification="Высшая категория"
            ),
            Employee(
                last_name="Николаева",
                first_name="Елена",
                middle_name="Игоревна",
                birth_date=datetime(1992, 4, 18).date(),
                address="Москва, ул. Весенняя, 12",
                phone="+79123456794",
                position="Медсестра процедурной",
                specialization="Физиотерапевтические процедуры",
                salary=45000.0,
                experience=6,
                schedule="2/2",
                qualification="Вторая категория"
            )
        ]

        # Добавляем процедурные кабинеты
        procedure_rooms = [
            ProcedureRoom(
                room_number="101",
                room_type="Массажный",
                equipment="Массажная кушетка, аромалампа, масла",
                capacity=1,
                is_available=True
            ),
            ProcedureRoom(
                room_number="102",
                room_type="Физиотерапевтический",
                equipment="Аппарат для грязелечения, ингалятор",
                capacity=2,
                is_available=True
            ),
            ProcedureRoom(
                room_number="103",
                room_type="Водный",
                equipment="Джакузи, гидромассажная установка",
                capacity=1,
                is_available=True
            ),
            ProcedureRoom(
                room_number="104",
                room_type="Физиотерапевтический",
                equipment="УФ-лампа, аппарат для электрофореза",
                capacity=1,
                is_available=True
            )
        ]

        # Добавляем гостиничные номера
        hotel_rooms = [
            HotelRoom(
                room_number="201",
                room_type="Стандарт одноместный",
                capacity=1,
                price_per_night=3500.0,
                amenities="Кондиционер, TV, Wi-Fi, санузел",
                is_available=True
            ),
            HotelRoom(
                room_number="202",
                room_type="Стандарт двухместный",
                capacity=2,
                price_per_night=5000.0,
                amenities="Кондиционер, TV, Wi-Fi, санузел, мини-бар",
                is_available=True
            ),
            HotelRoom(
                room_number="203",
                room_type="Стандарт двухместный",
                capacity=2,
                price_per_night=5000.0,
                amenities="Кондиционер, TV, Wi-Fi, санузел",
                is_available=True
            ),
            HotelRoom(
                room_number="301",
                room_type="Люкс",
                capacity=2,
                price_per_night=8000.0,
                amenities="Кондиционер, TV, Wi-Fi, санузел с джакузи, мини-бар, балкон",
                is_available=True
            ),
            HotelRoom(
                room_number="302",
                room_type="Люкс",
                capacity=3,
                price_per_night=10000.0,
                amenities="Кондиционер, TV, Wi-Fi, санузел с джакузи, мини-бар, балкон, гостиная",
                is_available=True
            )
        ]

        # Добавляем все в базу
        print("👥 Добавляем клиентов...")
        for client in clients:
            db.session.add(client)

        print("🏥 Добавляем процедуры...")
        for procedure in procedures:
            db.session.add(procedure)

        print("👨‍⚕️ Добавляем сотрудников...")
        for employee in employees:
            db.session.add(employee)

        print("🚪 Добавляем процедурные кабинеты...")
        for room in procedure_rooms:
            db.session.add(room)

        print("🏨 Добавляем гостиничные номера...")
        for room in hotel_rooms:
            db.session.add(room)

        db.session.commit()
        print("✅ Тестовые данные добавлены")

        # Выводим статистику
        print("\n📊 Статистика добавленных данных:")
        print(f"   👥 Клиенты: {len(clients)}")
        print(f"   🏥 Процедуры: {len(procedures)}")
        print(f"   👨‍⚕️ Сотрудники: {len(employees)}")
        print(f"   🚪 Процедурные кабинеты: {len(procedure_rooms)}")
        print(f"   🏨 Гостиничные номера: {len(hotel_rooms)}")

    except Exception as e:
        db.session.rollback()
        print(f"⚠️ Ошибка при добавлении тестовых данных: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    reset_database()