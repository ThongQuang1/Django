# charts/management/commands/import_csv.py
import csv
from pathlib import Path
from datetime import datetime

from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from django.utils.timezone import make_aware
from django.utils import timezone

from charts.models import Group, Product, Customer, Order, OrderItem


class Command(BaseCommand):
    help = "Import data from CSV into DB. Usage: python manage.py import_csv path/to/data.csv"

    def add_arguments(self, parser):
        parser.add_argument("csvfile", type=str, help="Path to CSV file")

    def handle(self, *args, **options):
        csvfile = options['csvfile']
        p = Path(csvfile)
        if not p.exists():
            self.stdout.write(self.style.ERROR(f"File not found: {csvfile}"))
            return

        with p.open(newline='', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            count = 0

            for row in reader:
                # --- Lấy dữ liệu từ từng cột ---
                tg = row.get("Thời gian tạo đơn") or row.get("Thoi gian tao don") or None
                ma_don = row.get("Mã đơn hàng") or row.get("Ma don hang")
                ma_kh = row.get("Mã khách hàng") or row.get("Ma khach hang")
                ten_kh = row.get("Tên khách hàng") or ""
                phan_khuc = row.get("Mô tả Phân Khúc Khách hàng") or row.get("Phân Khúc") or ""
                ma_nhom = (row.get("Mã nhóm hàng") or "").strip()
                ten_nhom = (row.get("Tên nhóm hàng") or "").strip()
                ma_mat = (row.get("Mã mặt hàng") or "").strip()
                ten_mat = (row.get("Tên mặt hàng") or "").strip()
                gia_nhap = row.get("Giá Nhập") or row.get("Gia Nhap") or ""
                sl = row.get("SL") or "0"
                don_gia = row.get("Đơn giá") or row.get("Don gia") or "0"
                thanh_tien = row.get("Thành tiền") or row.get("Thanh tien") or "0"

                # --- Hàm chuyển đổi số an toàn ---
                def to_float(x):
                    try:
                        return float(str(x).replace(",", "").strip())
                    except:
                        return 0.0

                # --- Group ---
                group = None
                if ma_nhom:
                    group, _ = Group.objects.get_or_create(
                        ma_nhom=ma_nhom,
                        defaults={"ten_nhom": ten_nhom}
                    )
                elif ten_nhom:
                    group, _ = Group.objects.get_or_create(
                        ten_nhom=ten_nhom,
                        defaults={"ma_nhom": ten_nhom}
                    )

                # --- Product ---
                if ma_mat:
                    prod, _ = Product.objects.get_or_create(
                        ma=ma_mat,
                        defaults={"ten": ten_mat, "group": group, "gia_nhap": to_float(gia_nhap)}
                    )
                else:
                    prod, _ = Product.objects.get_or_create(
                        ten=ten_mat,
                        defaults={"group": group, "gia_nhap": to_float(gia_nhap), "ma": ten_mat[:50]}
                    )

                # --- Customer ---
                if ma_kh:
                    cust, _ = Customer.objects.get_or_create(
                        ma=ma_kh,
                        defaults={"ten": ten_kh, "phan_khuc": phan_khuc}
                    )
                else:
                    cust, _ = Customer.objects.get_or_create(
                        ten=ten_kh,
                        defaults={"ma": ten_kh[:50], "phan_khuc": phan_khuc}
                    )

                # --- Order ---
                order, created = Order.objects.get_or_create(
                    ma_don=ma_don,
                    defaults={"customer": cust}
                )

                if tg:
                    dt = parse_datetime(tg)  # thử parse ISO trước
                    if not dt:
                        try:
                            # parse theo định dạng "1/1/2022  8:01:09 AM"
                            dt = datetime.strptime(tg.strip(), "%m/%d/%Y %I:%M:%S %p")
                        except Exception:
                            dt = None

                    if dt:
                        if dt.tzinfo is None:
                            dt = make_aware(dt, timezone.get_current_timezone())
                        order.thoi_gian = dt
                        order.save()

                # --- OrderItem ---
                OrderItem.objects.create(
                    order=order,
                    product=prod,
                    sl=int(float(sl)),
                    don_gia=to_float(don_gia),
                    thanh_tien=to_float(thanh_tien)
                )

                count += 1

            self.stdout.write(self.style.SUCCESS(f"Imported {count} rows from {csvfile}"))
