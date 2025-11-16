from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, DateField, TextAreaField, FloatField, IntegerField, SelectField, \
    DateTimeField
from wtforms.validators import DataRequired, Length, Email, Optional


class ClientForm(FlaskForm):
    last_name = StringField('Фамилия', validators=[DataRequired(), Length(max=64)])
    first_name = StringField('Имя', validators=[DataRequired(), Length(max=64)])
    middle_name = StringField('Отчество', validators=[Length(max=64)])
    phone = StringField('Телефон', validators=[DataRequired(), Length(max=20)])
    email = StringField('Email', validators=[Optional(), Email(), Length(max=120)])
    birth_date = DateField('Дата рождения', validators=[DataRequired()])
    address = StringField('Адрес', validators=[Length(max=200)])
    passport_data = StringField('Паспортные данные', validators=[Length(max=100)])
    medical_history = TextAreaField('Медицинская история')
    submit = SubmitField('Сохранить')


class ProcedureForm(FlaskForm):
    name = StringField('Название процедуры', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Описание')
    duration = IntegerField('Длительность (мин)', validators=[DataRequired()])
    cost = FloatField('Стоимость', validators=[DataRequired()])
    category = StringField('Категория', validators=[DataRequired(), Length(max=50)])
    requirements = TextAreaField('Медицинские показания')
    room_requirements = StringField('Требования к кабинету', validators=[Length(max=100)])
    submit = SubmitField('Сохранить')


class EmployeeForm(FlaskForm):
    last_name = StringField('Фамилия', validators=[DataRequired()])
    first_name = StringField('Имя', validators=[DataRequired()])
    middle_name = StringField('Отчество')
    birth_date = DateField('Дата рождения', validators=[DataRequired()])
    address = StringField('Адрес', validators=[DataRequired()])
    phone = StringField('Телефон', validators=[DataRequired()])
    position = StringField('Должность', validators=[DataRequired()])
    specialization = StringField('Специализация')
    salary = FloatField('Оклад', validators=[DataRequired()])
    experience = IntegerField('Стаж (лет)', validators=[DataRequired()])
    schedule = StringField('Режим работы', validators=[DataRequired()])
    qualification = StringField('Квалификация')
    submit = SubmitField('Сохранить')


class ProcedureRoomForm(FlaskForm):
    room_number = StringField('Номер кабинета', validators=[DataRequired(), Length(max=20)])
    room_type = StringField('Тип кабинета', validators=[DataRequired(), Length(max=50)])
    equipment = TextAreaField('Оборудование')
    capacity = IntegerField('Вместимость', default=1)
    is_available = SelectField('Доступность', choices=[(True, 'Доступен'), (False, 'Недоступен')], coerce=bool)
    submit = SubmitField('Сохранить')


class HotelRoomForm(FlaskForm):
    room_number = StringField('Номер комнаты', validators=[DataRequired(), Length(max=10)])
    room_type = StringField('Тип номера', validators=[DataRequired(), Length(max=50)])
    capacity = IntegerField('Вместимость', validators=[DataRequired()])
    price_per_night = FloatField('Стоимость за ночь', validators=[DataRequired()])
    amenities = TextAreaField('Удобства')
    is_available = SelectField('Доступность', choices=[(True, 'Свободен'), (False, 'Занят')], coerce=bool)
    submit = SubmitField('Сохранить')


class RoomBookingForm(FlaskForm):
    client_id = SelectField('Клиент', coerce=int, validators=[DataRequired()])
    room_id = SelectField('Номер', coerce=int, validators=[DataRequired()])
    check_in_date = DateField('Дата заезда', validators=[DataRequired()])
    check_out_date = DateField('Дата выезда', validators=[DataRequired()])
    status = SelectField('Статус', choices=[
        ('confirmed', 'Подтверждено'),
        ('checked_in', 'Заселен'),
        ('checked_out', 'Выселен'),
        ('cancelled', 'Отменено')
    ])
    special_requests = TextAreaField('Особые пожелания')
    submit = SubmitField('Сохранить')


class ProcedureScheduleForm(FlaskForm):
    room_id = SelectField('Кабинет', coerce=int, validators=[DataRequired()])
    employee_id = SelectField('Сотрудник', coerce=int, validators=[DataRequired()])
    procedure_id = SelectField('Процедура', coerce=int, validators=[DataRequired()])
    client_id = SelectField('Клиент', coerce=int, validators=[DataRequired()])
    start_time = DateTimeField('Время начала', format='%Y-%m-%dT%H:%M', validators=[DataRequired()])
    end_time = DateTimeField('Время окончания', format='%Y-%m-%dT%H:%M', validators=[DataRequired()])
    status = SelectField('Статус', choices=[
        ('scheduled', 'Запланировано'),
        ('in_progress', 'В процессе'),
        ('completed', 'Завершено'),
        ('cancelled', 'Отменено')
    ])
    submit = SubmitField('Сохранить')