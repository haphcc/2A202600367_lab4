from typing import Dict, List


# Mock data: mon dac sac co gia cao hon cac mon pho bien
RESTAURANT_DB: Dict[str, List[dict]] = {
    "Hoàn Kiếm": [
        {
            "RestaurantName": "Bún Chả Hàng Mành",
            "Food": "Bún chả đặc biệt",
            "Price": 120000,
        },
        {
            "RestaurantName": "Phở Bát Đàn",
            "Food": "Phở bò tái lăn",
            "Price": 95000,
        },
        {
            "RestaurantName": "Chả Cá Lã Vọng",
            "Food": "Chả cá Lã Vọng",
            "Price": 300000,
        },
    ],
    "Ba Đình": [
        {
            "RestaurantName": "Bún Ốc Cô Huệ",
            "Food": "Bún ốc truyền thống",
            "Price": 65000,
        },
        {
            "RestaurantName": "Nem Nướng Phan Kế Bính",
            "Food": "Nem nướng đặc biệt",
            "Price": 85000,
        },
    ],
    "Đống Đa": [
        {
            "RestaurantName": "Bún Đậu Cây Đa",
            "Food": "Bún đậu mắm tôm đầy đủ",
            "Price": 70000,
        },
        {
            "RestaurantName": "Lẩu Nấm Phố Huế",
            "Food": "Lẩu nấm cao cấp",
            "Price": 220000,
        },
    ],
    "Cầu Giấy": [
        {
            "RestaurantName": "Phở Cuốn Ngũ Xã 2",
            "Food": "Phở cuốn bò xào",
            "Price": 90000,
        },
        {
            "RestaurantName": "Bún Riêu Cua Quan Hoa",
            "Food": "Bún riêu cua đặc biệt",
            "Price": 80000,
        },
    ],
    "Thanh Xuân": [
        {
            "RestaurantName": "Bún Bò Huế Nguyễn Trãi",
            "Food": "Bún bò Huế tô lớn",
            "Price": 85000,
        },
        {
            "RestaurantName": "Lẩu Thái Royal City",
            "Food": "Lẩu Thái hải sản",
            "Price": 240000,
        },
    ],
    "Hoàng Mai": [
        {
            "RestaurantName": "Bánh Cuốn Tân Mai",
            "Food": "Bánh cuốn chả quế",
            "Price": 55000,
        },
        {
            "RestaurantName": "Bún Cá Đền Lừ",
            "Food": "Bún cá rô đồng",
            "Price": 75000,
        },
    ],
}


def format_price(price: int) -> str:
    """Format gia tien theo kieu 300.000đ."""
    return f"{price:,}".replace(",", ".") + "đ"


def search_restaurants(district: str) -> str:
    """
    Tra cuu RESTAURANT_DB theo key district.
    Neu tim thay: tra ve danh sach quan an de doc, bao gom mon va gia.
    Neu khong tim thay: tra ve thong bao khong co quan an.
    """
    restaurants = RESTAURANT_DB.get(district)
    if not restaurants:
        return f"Không có quán ăn trong quận {district}."

    lines = [f"Danh sách quán ăn tại quận {district}:"]
    for index, item in enumerate(restaurants, start=1):
        lines.append(
            f"{index}. {item['RestaurantName']} | Món: {item['Food']} | Giá: {format_price(item['Price'])}"
        )
    return "\n".join(lines)


def search_foods(food_keyword: str) -> str:
    """Tim mon an theo tu khoa va hien thi quan ban, gia tien."""
    matches = []
    keyword = food_keyword.strip().lower()

    for district, restaurants in RESTAURANT_DB.items():
        for item in restaurants:
            if keyword in item["Food"].lower():
                matches.append(
                    f"- {item['Food']} | Quán: {item['RestaurantName']} | Quận: {district} | Giá: {format_price(item['Price'])}"
                )

    if not matches:
        return f"Không tìm thấy món phù hợp với từ khóa: {food_keyword}."
    return "Kết quả tìm món:\n" + "\n".join(matches)


def calculate_price(district: str, people: int) -> str:
    """Uoc tinh tong chi phi cho so nguoi dua tren gia trung binh theo quan."""
    restaurants = RESTAURANT_DB.get(district)
    if not restaurants:
        return f"Không có dữ liệu quán ăn trong quận {district} để tính chi phí."

    if people <= 0:
        return "Số người phải lớn hơn 0."

    avg_price = sum(item["Price"] for item in restaurants) // len(restaurants)
    total = avg_price * people
    return (
        f"Tổng chi phí ước tính cho {people} người tại quận {district}: "
        f"{format_price(total)} (giá trung bình {format_price(avg_price)}/người)."
    )
