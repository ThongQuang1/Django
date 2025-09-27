# charts/views.py
from django.shortcuts import render
from django.http import JsonResponse, HttpResponseBadRequest
from django.db.models import Sum
from .models import OrderItem
from .models import Order
from .models import Customer
from .models import Product
from .models import Group
from django.db.models.functions import ExtractWeekDay
from django.db.models.functions import ExtractDay
from django.db.models import Count
from django.db.models import Sum, F, Subquery, OuterRef
import numpy as np
from django.db.models.functions import ExtractMonth



def dashboard(request):
    """Render dashboard template (page chứa menu Q1..Q12)."""
    return render(request, "charts/dashboard.html")


def api_q1(request):
    """
    API Q1: Doanh số bán hàng theo Mặt hàng.
    Trả về list of dicts:
    [{ "Mat_hang": "MA01 - Ten", "ma": "...", "ten":"...", "nhom":"...", "doanhthu":..., "doanhthuM":..., "sl":... }, ...]
    """
    qs = (
        OrderItem.objects
        .select_related('product', 'product__group')
        .values(
            'product__ma', 'product__ten',
            'product__group__ma_nhom', 'product__group__ten_nhom'
        )
        .annotate(doanhthu=Sum('thanh_tien'), sl=Sum('sl'))
        .order_by('-doanhthu')
    )

    out = []
    for r in qs:
        ma = r.get('product__ma') or ""
        ten = r.get('product__ten') or ""
        nhom_ma = r.get('product__group__ma_nhom') or ""
        nhom_ten = r.get('product__group__ten_nhom') or ""
        doanhthu = r.get('doanhthu') or 0.0
        sl = r.get('sl') or 0
        out.append({
            "Mat_hang": f"{ma} - {ten}",
            "ma": ma,
            "ten": ten,
            "nhom": nhom_ma,
            "nhom_ten": nhom_ten,
            "doanhthu": float(doanhthu),
            "doanhthuM": round(float(doanhthu) / 1e6, 3),
            "sl": int(sl)
        })
    return JsonResponse(out, safe=False)


def api_q2(request):
    """
    API Q2: Doanh số bán hàng theo Nhóm hàng.
    Trả về list:
    [{ "Nhom_hang": "[MA_NHOM] Ten nhom", "ma": "...", "ten":"...", "doanhthu":..., "doanhthuM":..., "sl":... }, ...]
    """
    qs = (
        OrderItem.objects
        .select_related('product', 'product__group')
        .values('product__group__ma_nhom', 'product__group__ten_nhom')
        .annotate(doanhthu=Sum('thanh_tien'), sl=Sum('sl'))
        .order_by('-doanhthu')
    )

    out = []
    for r in qs:
        ma = r.get('product__group__ma_nhom') or ""
        ten = r.get('product__group__ten_nhom') or ""
        doanhthu = r.get('doanhthu') or 0.0
        sl = r.get('sl') or 0
        out.append({
            "Nhom_hang": f"[{ma}] {ten}",
            "ma": ma,
            "ten": ten,
            "doanhthu": float(doanhthu),
            "doanhthuM": round(float(doanhthu) / 1e6, 3),
            "sl": int(sl)
        })
    return JsonResponse(out, safe=False)

# charts/views.py (bổ sung cho Q3)


def api_q3(request):
    """
    API Q3: Doanh số bán hàng theo Tháng (T01..T12).
    Trả về list:
    [{ "Thang": "T01", "doanhthu":..., "doanhthuM":..., "sl":... }, ...]
    """
    qs = (
        OrderItem.objects
        .select_related('order')
        .annotate(month=ExtractMonth('order__thoi_gian'))
        .values('month')
        .annotate(doanhthu=Sum('thanh_tien'), sl=Sum('sl'))
        .order_by('month')
    )

    # chuẩn hóa dữ liệu
    out = []
    for r in qs:
        m = r.get('month')
        if m is None:
            thang = "Khac"
        else:
            thang = f"T{str(m).zfill(2)}"
        doanhthu = r.get('doanhthu') or 0.0
        sl = r.get('sl') or 0
        out.append({
            "Thang": thang,
            "doanhthu": float(doanhthu),
            "doanhthuM": round(float(doanhthu) / 1e6, 3),
            "sl": int(sl)
        })

    # sort theo thứ tự T01..T12..Khac
    order = [f"T{str(i).zfill(2)}" for i in range(1, 13)] + ["Khac"]
    out.sort(key=lambda d: order.index(d["Thang"]) if d["Thang"] in order else 999)

    return JsonResponse(out, safe=False)

# charts/views.py (bổ sung cho Q4)

def api_q4(request):
    """
    API Q4: Doanh thu trung bình theo Ngày trong tuần.
    - Tính tổng doanh thu theo ngày trong tuần (Thứ 2..CN).
    - Sau đó chia trung bình theo số tuần trong dữ liệu (ước lượng bằng 52).
    """
    qs = (
        OrderItem.objects
        .select_related("order")
        .annotate(weekday=ExtractWeekDay("order__thoi_gian"))  # Django: 1=CN, 2=Thứ 2..7=Thứ 7
        .values("weekday")
        .annotate(doanhthu=Sum("thanh_tien"), sl=Sum("sl"))
        .order_by("weekday")
    )

    days_vi = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "CN"]
    out = []
    # Django weekday: CN=1 -> map sang index 6
    mapping = {2:0, 3:1, 4:2, 5:3, 6:4, 7:5, 1:6}

    rolled = {mapping[r["weekday"]]: r for r in qs if r["weekday"] is not None}

    for i, label in enumerate(days_vi):
        if i in rolled:
            r = rolled[i]
            doanhthu = r.get("doanhthu") or 0.0
            sl = r.get("sl") or 0
        else:
            doanhthu = 0.0
            sl = 0
        out.append({
            "Thu_trong_tuan": i,
            "Ngay_Label": label,
            "Doanhthu_TB": round(float(doanhthu) / 52, 2),
            "SL_TB": round(float(sl) / 52, 2),
        })

    return JsonResponse(out, safe=False)


# charts/views.py (bổ sung cho Q5)
def api_q5(request):
    """
    API Q5: Doanh số trung bình theo Ngày trong tháng.
    - Tính tổng doanh thu + số lượng theo ngày trong tháng (1..31).
    - Sau đó chia trung bình theo 12 tháng.
    """
    qs = (
        OrderItem.objects
        .select_related("order")
        .annotate(day=ExtractDay("order__thoi_gian"))  # 1..31
        .values("day")
        .annotate(doanhthu=Sum("thanh_tien"), sl=Sum("sl"))
        .order_by("day")
    )

    rolled = {r["day"]: r for r in qs if r["day"] is not None}
    daily = []

    for i in range(1, 32):  # Ngày 1..31
        if i in rolled:
            r = rolled[i]
            doanhthu = r.get("doanhthu") or 0.0
            sl = r.get("sl") or 0
        else:
            doanhthu = 0.0
            sl = 0
        daily.append({
            "Ngay": i,
            "Ngay_Label": f"Ngày {i:02d}",
            "Doanhthu_TB": round(float(doanhthu) / 12, 2),
            "SL_TB": round(float(sl) / 12, 2),
        })

    return JsonResponse(daily, safe=False)

# charts/views.py (bổ sung cho Q6)
from django.db.models.functions import ExtractHour

def api_q6(request):
    """
    API Q6: Doanh số bán hàng theo Khung giờ (0–23).
    - Gom nhóm theo giờ trong ngày.
    - Chia trung bình theo 365 ngày.
    - Chỉ trả về từ 08:00 đến 23:59.
    """
    from django.db.models.functions import ExtractHour
    from django.db.models import Sum
    from .models import OrderItem

    qs = (
        OrderItem.objects
        .select_related("order")
        .annotate(hour=ExtractHour("order__thoi_gian"))
        .values("hour")
        .annotate(doanhthu=Sum("thanh_tien"), sl=Sum("sl"))
        .order_by("hour")
    )

    hourly = []
    for i in range(8, 24):  # chỉ từ 08h đến 23h
        if any(r["hour"] == i for r in qs):
            r = next(r for r in qs if r["hour"] == i)
            doanhthu = r.get("doanhthu") or 0.0
            sl = r.get("sl") or 0
        else:
            doanhthu = 0.0
            sl = 0

        khunggio = f"{i:02d}:00 - {i:02d}:59"
        hourly.append({
            "Gio": i,
            "Khung_gio": khunggio,
            "Doanhthu_TB": round(float(doanhthu) / 365, 2),
            "SL_TB": round(float(sl) / 365, 2),
        })

    return JsonResponse(hourly, safe=False)

def api_q7(request):
    """
    API Q7: Xác suất bán hàng theo Nhóm hàng
    - Tổng số đơn hàng duy nhất
    - Gom nhóm theo nhóm hàng (mã + tên)
    - Tính số đơn hàng có nhóm hàng đó / tổng số đơn
    """
    total_orders = Order.objects.count()

    qs = (
        OrderItem.objects
        .values("product__group__ma_nhom", "product__group__ten_nhom")
        .annotate(so_don=Count("order", distinct=True))
        .order_by("-so_don")
    )

    result = []
    for r in qs:
        ma = r["product__group__ma_nhom"]
        ten = r["product__group__ten_nhom"]
        so_don = r["so_don"]
        xac_suat = so_don / total_orders if total_orders else 0
        result.append({
            "Ma_nhom_hang": ma,
            "Ten_nhom_hang": ten,
            "SoDonHang": so_don,
            "XacSuat": round(xac_suat, 4),
            "Label_Y": f"[{ma}] {ten}",
        })

    return JsonResponse(result, safe=False)


# charts/views.py (bổ sung cho Q8)
#def api_q8(request)
    """
    API Q8: Xác suất bán hàng theo Nhóm hàng (theo Tháng)
    - Với mỗi tháng: tổng số đơn hàng duy nhất
    - Với mỗi nhóm hàng trong tháng: số đơn hàng có nhóm hàng đó
    - Tỷ trọng = số đơn nhóm / tổng số đơn trong tháng
    """
    # Tổng số đơn theo tháng
    total_monthly = (
        Order.objects
        .annotate(thang=ExtractMonth("ngay_tao"))
        .values("thang")
        .annotate(total=Count("id", distinct=True))
    )
    total_map = {r["thang"]: r["total"] for r in total_monthly}

    # Gom nhóm theo (tháng, nhóm hàng)
    qs = (
        OrderItem.objects
        .annotate(thang=ExtractMonth("order__ngay_tao"))
        .values("thang", "product__manhom__tennhom", "product__manhom__tennhom")
        .annotate(so_don=Count("order", distinct=True))
        .order_by("thang")
    )

    result = []
    for r in qs:
        thang = r["thang"]
        so_don = r["so_don"]
        total = total_map.get(thang, 1)
        ma = r["product__manhom__tennhom"]
        ten = r["product__manhom__tennhom"]
        result.append({
            "Thang": thang,
            "Ma_nhom_hang": ma,
            "Ten_nhom_hang": ten,
            "Label_Y": f"[{ma}] {ten}",
            "SoDonHang": so_don,
            "TyTrongTheoThang": round(so_don / total, 4),
        })

    return JsonResponse(result, safe=False)

# charts/views.py (Q8)
from django.http import JsonResponse
from django.db.models import Count
from django.db.models.functions import ExtractMonth
from .models import Order, OrderItem

def api_q8(request):
    """
    API Q8: Xác suất bán hàng theo Nhóm hàng (theo Tháng)
    - Với mỗi tháng: tổng số đơn hàng duy nhất
    - Với mỗi nhóm hàng trong tháng: số đơn hàng có nhóm hàng đó
    - Tỷ trọng = số đơn nhóm / tổng số đơn trong tháng
    """
    # Tổng số đơn theo tháng
    total_monthly = (
        Order.objects
        .annotate(thang=ExtractMonth("thoi_gian"))
        .values("thang")
        .annotate(total=Count("id", distinct=True))
    )
    total_map = {r["thang"]: r["total"] for r in total_monthly}

    # Gom nhóm theo (tháng, nhóm hàng)
    qs = (
        OrderItem.objects
        .annotate(thang=ExtractMonth("order__thoi_gian"))
        .values("thang", "product__group__ma_nhom", "product__group__ten_nhom")
        .annotate(so_don=Count("order", distinct=True))
        .order_by("thang")
    )

    result = []
    for r in qs:
        thang = r["thang"]
        so_don = r["so_don"]
        total = total_map.get(thang, 1)  # tránh chia 0
        ma = r["product__group__ma_nhom"]
        ten = r["product__group__ten_nhom"]
        result.append({
            "Thang": thang,
            "Ma_nhom_hang": ma,
            "Ten_nhom_hang": ten,
            "Label_Y": f"[{ma}] {ten}",
            "SoDonHang": so_don,
            "TyTrongTheoThang": round(so_don / total, 4),
        })

    return JsonResponse(result, safe=False)

# charts/views.py (Q9)
#def api_q9(request):
    """
    API Q9: Pareto chart theo Nhóm hàng
    - Tính tổng doanh thu theo Nhóm hàng
    - Tính % tích lũy theo thứ tự giảm dần
    """
    qs = (
        OrderItem.objects
        .values("product__group__ma_nhom", "product__group__ten_nhom")
        .annotate(doanhthu=Sum(F("sl") * F("don_gia"))) 
    )

    data = []
    for r in qs:
        data.append({
            "Ma_nhom_hang": r["product__group__ma_nhom"],
            "Ten_nhom_hang": r["product__group__ten_nhom"],
            "DoanhThu": float(r["doanhthu"] or 0)
        })

    # Sort giảm dần
    data.sort(key=lambda d: d["DoanhThu"], reverse=True)

    tong = sum(d["DoanhThu"] for d in data) or 1
    cum = 0
    for d in data:
        cum += d["DoanhThu"]
        d["TyTrong"] = d["DoanhThu"] / tong
        d["TichLuy"] = cum / tong

    return JsonResponse(data, safe=False)
# charts/views.py (Q9)
from django.db.models import Count
from django.http import JsonResponse

def api_q9(request):
    """
    Q9: Xác suất bán hàng của mặt hàng theo nhóm hàng
    - Tính số đơn hàng duy nhất mà mỗi mặt hàng xuất hiện
    - Tính tổng số đơn hàng của mỗi nhóm hàng
    - Tính xác suất = so_don_hang / tong_so_don_nhom
    """
    # Lấy dữ liệu từng mặt hàng
    qs = (
        OrderItem.objects
        .values("product__id", "product__ten", "product__group__ma_nhom", "product__group__ten_nhom")
        .annotate(so_don_hang=Count("order", distinct=True))
    )

    # Gom theo nhóm hàng
    tong_theo_nhom = {}
    for r in qs:
        nhom = r["product__group__ma_nhom"] or "KHAC"
        tong_theo_nhom[nhom] = tong_theo_nhom.get(nhom, 0) + r["so_don_hang"]

    # Thêm xác suất
    data = []
    for r in qs:
        nhom = r["product__group__ma_nhom"] or "KHAC"
        tong = tong_theo_nhom[nhom]
        data.append({
            "NhomHang": nhom,
            "TenNhom": r["product__group__ten_nhom"] or "Khác",
            "MatHang": r["product__ten"],
            "SoDonHang": r["so_don_hang"],
            "TongSoDon": tong,
            "XacSuat": r["so_don_hang"] / tong if tong > 0 else 0
        })

    return JsonResponse({"Data": data}, safe=False)

# charts/views.py (Q10)
#def api_q10(request):
    """
    API Q10: Pareto chart theo Mặt hàng trong Nhóm hàng top 1 doanh thu
    """
    # Tìm nhóm hàng có doanh thu lớn nhất
    qs_group = (
        OrderItem.objects
        .values("product__nhomhang__ma_nhom", "product__nhomhang__ten_nhom")
        .annotate(doanhthu=Sum(F("so_luong") * F("don_gia")))
    )

    if not qs_group:
        return JsonResponse([], safe=False)

    top_group = max(qs_group, key=lambda x: x["doanhthu"] or 0)

    # Lấy doanh thu theo mặt hàng trong nhóm đó
    qs_items = (
        OrderItem.objects
        .filter(product__nhomhang__ma_nhom=top_group["product__nhomhang__ma_nhom"])
        .values("product__ma_hang", "product__ten_hang")
        .annotate(doanhthu=Sum(F("so_luong") * F("don_gia")))
    )

    data = []
    for r in qs_items:
        data.append({
            "Ma_hang": r["product__ma_hang"],
            "Ten_hang": r["product__ten_hang"],
            "DoanhThu": float(r["doanhthu"] or 0)
        })

    # Sort giảm dần và tính % tích lũy
    data.sort(key=lambda d: d["DoanhThu"], reverse=True)
    tong = sum(d["DoanhThu"] for d in data) or 1
    cum = 0
    for d in data:
        cum += d["DoanhThu"]
        d["TyTrong"] = d["DoanhThu"] / tong
        d["TichLuy"] = cum / tong

    return JsonResponse({
        "TopGroup": {
            "Ma_nhom_hang": top_group["product__nhomhang__ma_nhom"],
            "Ten_nhom_hang": top_group["product__nhomhang__ten_nhom"],
            "TongDoanhThu": float(top_group["doanhthu"] or 0),
        },
        "Items": data
    }, safe=False)
# charts/views.py (Q10)
#def api_q10(request):
    """    Q10: Xác suất mua theo tháng của mặt hàng theo nhóm hàng
    - Tính số đơn hàng duy nhất mà mỗi mặt hàng xuất hiện trong từng tháng
    - Tính tổng số đơn hàng theo nhóm hàng trong từng tháng
    - Xác suất = don_hang / tong_don_theo_nhom_thang
    """
    # Lấy số đơn hàng theo (nhóm, tháng, mặt hàng)
    qs = (
        OrderItem.objects
        .values(
            nhom=F("product__group__ma_nhom"),
            ten_nhom=F("product__group__ten_nhom"),
            ma_sp=F("product__ma"),
            ten_sp=F("product__ten"),
            thang=ExtractMonth(F("order__thoi_gian")),
        )
        .annotate(don_hang=Count("order", distinct=True))
        .order_by("nhom", "thang", "ma_sp")
    )

    # Gom tổng đơn hàng theo nhóm & tháng
    tong_theo_nhom_thang = {}
    for r in qs:
        key = (r["nhom"], r["thang"])
        tong_theo_nhom_thang[key] = tong_theo_nhom_thang.get(key, 0) + r["don_hang"]

    # Thêm xác suất
    data = []
    for r in qs:
        key = (r["nhom"], r["thang"])
        tong = tong_theo_nhom_thang[key]
        data.append({
            "NhomHang": r["nhom"] or "KHAC",
            "TenNhom": r["ten_nhom"] or "Khác",
            "MaHang": r["ma_sp"],
            "TenHang": r["ten_sp"],
            "Thang": r["thang"],
            "DonHang": r["don_hang"],
            "TongDon": tong,
            "XacSuat": r["don_hang"] / tong if tong > 0 else 0,
        })

    return JsonResponse({"Data": data}, safe=False)
# def api_q10(request):
    """
    Q10: Xác suất mua theo tháng của mặt hàng theo nhóm hàng (Sử dụng Subquery)
    - Tối ưu hóa bằng cách dùng Subquery để thực hiện 2 cấp độ tổng hợp.
    """
    # Bước 1: Định nghĩa Subquery để tính tổng đơn hàng theo (nhóm, tháng)
    # OuterRef('nhom') và OuterRef('thang') sẽ tham chiếu đến các giá trị
    # của truy vấn chính bên ngoài.
    total_orders_subquery = (
        OrderItem.objects
        .filter(
            product__group__ma_nhom=OuterRef('nhom'),
            order__thoi_gian__month=OuterRef('thang')
        )
        .values('product__group__ma_nhom', 'order__thoi_gian__month') # Group by
        .annotate(total=Count('order', distinct=True))
        .values('total')
    )

    # Bước 2: Thực hiện truy vấn chính
    qs = (
        OrderItem.objects
        .values(
            nhom=F("product__group__ma_nhom"),
            ten_nhom=F("product__group__ten_nhom"),
            ma_sp=F("product__ma"),
            ten_sp=F("product__ten"),
            thang=ExtractMonth("order__thoi_gian"),
        )
        # Cấp 1: Tính số đơn hàng của từng mặt hàng trong tháng
        .annotate(don_hang=Count("order", distinct=True))
        # Cấp 2: Gắn kết quả từ Subquery vào mỗi hàng
        .annotate(
            tong_don_theo_nhom_thang=Subquery(total_orders_subquery)
        )
        # Tính xác suất ngay trong database
        .annotate(
            xac_suat=F('don_hang') * 1.0 / F('tong_don_theo_nhom_thang')
        )
        .order_by("nhom", "thang", "ma_sp")
    )

    # Bước 3: Định dạng lại dữ liệu JSON
    data = [
        {
            "NhomHang": r["nhom"] or "KHAC",
            "TenNhom": r["ten_nhom"] or "Khác",
            "MaHang": r["ma_sp"],
            "TenHang": r["ten_sp"],
            "Thang": r["thang"],
            "DonHang": r["don_hang"],
            "TongDon": r["tong_don_theo_nhom_thang"],
            "XacSuat": r["xac_suat"] if r["tong_don_theo_nhom_thang"] and r["tong_don_theo_nhom_thang"] > 0 else 0,
        }
        for r in qs
    ]

    return JsonResponse({"Data": data}, safe=False)

# charts/views.py
from django.db.models import Count
from django.http import JsonResponse

def api_q10(request):
    """
    Q10: Xác suất mua theo tháng của mặt hàng theo nhóm hàng
    Trả về JSON:
    [
      {
        "NhomHang": "BOT",
        "TenNhom": "Bột",
        "Thang": 1,
        "MaHang": "SP01",
        "TenHang": "Sản phẩm A",
        "SoDonHang": 5,
        "TongDonNhom": 20,
        "XacSuat": 0.25
      },
      ...
    ]
    """
    from .models import OrderItem

    # số đơn hàng duy nhất mỗi (nhóm, tháng, mặt hàng)
    qs_items = (
        OrderItem.objects
        .values(
            "product__ma",
            "product__ten",
            "product__group__ma_nhom",
            "product__group__ten_nhom",
            "order__thoi_gian__month"
        )
        .annotate(so_don_hang=Count("order", distinct=True))
    )

    # tổng số đơn hàng theo (nhóm, tháng)
    qs_group = (
        OrderItem.objects
        .values("product__group__ma_nhom", "order__thoi_gian__month")
        .annotate(tong_don=Count("order", distinct=True))
    )
    tong_lookup = {
        (r["product__group__ma_nhom"] or "KHAC", r["order__thoi_gian__month"] or 0): r["tong_don"]
        for r in qs_group
    }

    data = []
    for r in qs_items:
        nhom = r["product__group__ma_nhom"] or "KHAC"
        thang = r["order__thoi_gian__month"] or 0
        tong = tong_lookup.get((nhom, thang), 0)
        data.append({
            "NhomHang": nhom,
            "TenNhom": r["product__group__ten_nhom"] or "Khác",
            "Thang": thang,
            "MaHang": r["product__ma"],
            "TenHang": r["product__ten"],
            "SoDonHang": r["so_don_hang"],
            "TongDonNhom": tong,
            "XacSuat": r["so_don_hang"] / tong if tong > 0 else 0
        })

    return JsonResponse(data, safe=False)


# charts/views.py (Q11)
# def api_q11(request):
    """
    API Q11: Phân phối lượt mua hàng của khách hàng
    - Đếm số đơn hàng duy nhất của từng KH
    - Trả về danh sách {MaKH, SoLuot}
    - Kèm báo cáo tổng quan
    """
    # Đếm số đơn hàng unique per khách hàng
    qs = (
        Order.objects
        .values("customer__ma_kh", "customer__ten_kh")
        .annotate(soLuot=Count("ma_don", distinct=True))
    )

    data = []
    for r in qs:
        data.append({
            "MaKH": r["customer__ma_kh"],
            "TenKH": r["customer__ten_kh"],
            "SoLuot": r["soLuot"]
        })

    total = len(data)
    one_time = sum(1 for d in data if d["SoLuot"] == 1)
    repeat = total - one_time
    repeat_rate = repeat / total * 100 if total > 0 else 0
    max_luot = max([d["SoLuot"] for d in data], default=0)

    # mode (giá trị lượt mua phổ biến nhất)
    freq = {}
    for d in data:
        freq[d["SoLuot"]] = freq.get(d["SoLuot"], 0) + 1
    mode = max(freq.items(), key=lambda x: x[1])[0] if freq else None

    return JsonResponse({
        "Summary": {
            "TotalCustomers": total,
            "OneTimeBuyers": one_time,
            "RepeatBuyers": repeat,
            "RepeatRate": round(repeat_rate, 2),
            "MaxPurchases": max_luot,
            "MostCommonPurchases": mode,
        },
        "Data": data
    }, safe=False)
# charts/views.py
from django.db.models import Count
from django.http import JsonResponse

def api_q11(request):
    """
    Q11: Phân phối lượt mua hàng của khách hàng
    Trả về JSON: mỗi khách hàng với số lượt mua (số đơn hàng duy nhất)
    [
      {"MaKH": "C001", "SoLuot": 3},
      {"MaKH": "C002", "SoLuot": 1},
      ...
    ]
    """
    from .models import Order

    qs = (
        Order.objects
        .values("customer__ma")  # Mã khách hàng
        .annotate(so_luot=Count("id", distinct=True))
    )

    data = [
        {"MaKH": r["customer__ma"], "SoLuot": r["so_luot"]}
        for r in qs
    ]

    return JsonResponse(data, safe=False)


# charts/views.py (Q12)
from django.db.models import Sum

def api_q12(request):
    """
    API Q12: Phân phối mức chi trả của khách hàng
    - Tổng chi tiêu của mỗi KH (sum thành tiền)
    - Trả về danh sách + thống kê tổng quan
    """
    qs = (
        Order.objects
        .values("customer__ma_kh", "customer__ten_kh")
        .annotate(muc_chi_tra=Sum("thanh_tien"))
    )

    data = []
    values = []
    for r in qs:
        muc = r["muc_chi_tra"] or 0
        values.append(muc)
        data.append({
            "MaKH": r["customer__ma_kh"],
            "TenKH": r["customer__ten_kh"],
            "MucChiTra": muc
        })

    total = len(values)
    avg = float(np.mean(values)) if values else 0
    median = float(np.median(values)) if values else 0
    max_val = max(values) if values else 0
    min_val = min(values) if values else 0
    mode_val = max(set(values), key=values.count) if values else None
    q90 = float(np.quantile(values, 0.9)) if values else 0
    high_count = sum(1 for v in values if v >= q90)
    high_rate = high_count / total * 100 if total > 0 else 0

    return JsonResponse({
        "Summary": {
            "TotalCustomers": total,
            "AvgSpending": round(avg, 2),
            "MedianSpending": round(median, 2),
            "MaxSpending": max_val,
            "MinSpending": min_val,
            "MostCommonSpending": mode_val,
            "HighSpendingThreshold": q90,
            "HighSpendingCustomers": high_count,
            "HighSpendingRate": round(high_rate, 2)
        },
        "Data": data
    }, safe=False)

# charts/views.py
from django.db.models import Sum
from django.http import JsonResponse

def api_q12(request):
    """
    Q12: Phân phối mức chi trả của khách hàng
    Trả về JSON:
    [
      {"MaKH": "C001", "MucChiTra": 1200000},
      {"MaKH": "C002", "MucChiTra": 450000},
      ...
    ]
    """
    from .models import OrderItem

    qs = (
        OrderItem.objects
        .values("order__customer__ma")
        .annotate(muc_chi_tra=Sum("thanh_tien"))
    )

    data = [
        {"MaKH": r["order__customer__ma"], "MucChiTra": r["muc_chi_tra"]}
        for r in qs if r["order__customer__ma"] is not None
    ]

    return JsonResponse(data, safe=False)



def api_q_dispatch(request, q):
    """
    Generic dispatcher for /api/q<int>/ :
    - q == 1 -> api_q1
    - q == 2 -> api_q2
    - else -> informative error (implement other Qs later)
    """
    if q == 1:
        return api_q1(request)
    if q == 2:
        return api_q2(request)
    if q == 3:
        return api_q3(request)
    if q == 4:
        return api_q4(request)
    if q == 5:
        return api_q5(request)
    if q == 6:
        return api_q6(request)
    if q == 7:
        return api_q7(request)
    if q == 8:
        return api_q8(request)
    if q == 9:
        return api_q9(request)
    if q == 10:
        return api_q10(request)
    if q == 11:
        return api_q11(request)
    if q == 12:
        return api_q12(request)


    # Not implemented yet for other Qs
    return HttpResponseBadRequest(
        JsonResponse({
            "error": "API for this question not implemented yet",
            "message": f"Implement backend aggregator for q={q} in charts/views.py"
        }, safe=False).content
    )
