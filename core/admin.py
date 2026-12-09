# Импортируем io для работы с байтовыми потоками (нужно для Excel)
import io
from django.contrib import admin
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import path
# Импортируем библиотеку openpyxl для создания Excel-файлов
from openpyxl import Workbook
from .models import RoomType, Room, Booking, Review

# Словарь, описывающий, какие таблицы и поля доступны для выгрузки в отчет
REPORT_TABLES = {
    "Room": {"model": Room, "fields": ["id", "number", "floor"]},
    "Booking": {"model": Booking, "fields": ["id", "user_id", "room_id", "check_in", "total_price"]},
}

# Миксин (примесь) для добавления страницы отчета во все модели админки
class ReportMixin:
    # Переопределяем метод get_urls, чтобы добавить свой собственный URL
    def get_urls(self):
        urls = super().get_urls()
        # Добавляем путь /admin/report/
        custom = [path("report/", self.admin_site.admin_view(self.report_view), name="report_view")]
        return custom + urls

    # Логика обработки страницы отчета
    def report_view(self, request):
        # Если пользователь нажал кнопку "Скачать" (отправил POST-запрос)
        if request.method == "POST":
            selected = {}
            # Проходимся по всем доступным таблицам
            for tname, tinfo in REPORT_TABLES.items():
                # Если пользователь поставил галочку напротив таблицы
                if request.POST.get(f"table_{tname}"):
                    # Собираем только те поля, которые он выбрал
                    fields = [f for f in tinfo["fields"] if request.POST.get(f"field_{tname}_{f}")]
                    # Если выбрано хотя бы одно поле — добавляем таблицу в отчет
                    if fields: 
                        selected[tname] = fields
            
            # Если пользователь хоть что-то выбрал, генерируем Excel-файл
            if selected:
                # Создаем новую книгу Excel
                wb = Workbook()
                # Удаляем пустой лист по умолчанию
                wb.remove(wb.active)
                
                # Для каждой выбранной таблицы создаем свой лист
                for tname, fields in selected.items():
                    ws = wb.create_sheet(title=tname)
                    # Записываем заголовки (названия полей)
                    ws.append(fields)
                    # Достаем все записи из БД для этой таблицы
                    for obj in REPORT_TABLES[tname]["model"].objects.all():
                        # Записываем значения выбранных полей
                        ws.append([str(getattr(obj, f)) for f in fields])
                
                # Сохраняем книгу в оперативную память (буфер)
                buf = io.BytesIO()
                wb.save(buf)
                buf.seek(0) # Возвращаем курсор в начало файла
                
                # Формируем HTTP-ответ с файлом Excel
                resp = HttpResponse(buf.read(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                # Указываем браузеру, что файл нужно скачать, а не открывать
                resp["Content-Disposition"] = 'attachment; filename="report.xlsx"'
                return resp
        
        # Если это GET-запрос (пользователь просто открыл страницу), показываем форму
        return render(request, "admin/report.html", {"tables": REPORT_TABLES})

# Регистрируем модели в админке
@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin): 
    pass

# Для этих моделей подключаем наш ReportMixin, чтобы у них появилась кнопка отчета
@admin.register(Room)
class RoomAdmin(ReportMixin, admin.ModelAdmin): 
    pass

@admin.register(Booking)
class BookingAdmin(ReportMixin, admin.ModelAdmin): 
    pass