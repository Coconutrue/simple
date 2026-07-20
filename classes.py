from numbers import Number

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, RadioField
from wtforms.fields.simple import EmailField
from wtforms.validators import DataRequired, Optional


class main(FlaskForm):
    get_image = FileField('Выбрать изображение', validators=[DataRequired()])
    submit = SubmitField('Отправить')
    del_back = FileField('Убрать выделение', validators=[DataRequired()])
    submit_del = SubmitField('убрать фон')
    submit_back = SubmitField('Обработать новое изображение')