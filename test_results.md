# Test Results

Console logs below were captured from running the current agent in the lab4_agent workspace.

## Test 1 - Direct Answer (No Tool)
Input: `Xin chào! Tôi đang muốn ăn nhưng chưa biết ăn gì`

```text
=== TEST 1 ===
INPUT: Xin chào! Tôi đang muốn ăn nhưng chưa biết ăn gì
TOOL_CALLS: []
OUTPUT:
Chào bạn! Bạn có sở thích ăn món gì không? Ví dụ như phở, bún, hay món ăn vặt nào đó? Mình có thể gợi ý cho bạn những quán ngon ở Hà Nội!
```

## Test 2 - Single Tool Call
Input: `Tìm giúp tôi quán ăn bán món bánh cuốn`

```text
=== TEST 2 ===
INPUT: Tìm giúp tôi quán ăn bán món bánh cuốn
TOOL_CALLS: ['search_foods_tool']
OUTPUT:
Món ăn: Bánh cuốn chả quế
Địa chỉ quán ăn: Bánh Cuốn Tân Mai, Quận Hoàng Mai
Tổng chi phí ước tính cho ... người: (chỉ hiển thị khi bạn có nêu số lượng người)
```

## Test 3 - Multi-Step Tool Chaining
Input: `Tôi ở Hà Nội, muốn ăn chả cá 5 người với chi phí 300000đ. Tư vấn giúp!`

```text
=== TEST 3 ===
INPUT: Tôi ở Hà Nội, muốn ăn chả cá 5 người với chi phí 300000đ. Tư vấn giúp!
TOOL_CALLS: ['search_foods_tool', 'calculate_price_tool']
OUTPUT:
Món ăn: Chả cá Lã Vọng
Địa chỉ quán ăn: Chả Cá Lã Vọng, quận Hoàn Kiếm
Tổng chi phí ước tính cho 5 người: 1.500.000đ

Nếu bạn muốn thử món này, hãy chuẩn bị sẵn sàng cho một bữa ăn thật ngon miệng nhé!
```

## Test 4 - Missing Info / Clarification
Input: `Tôi muốn ăn đồ mặn.`

```text
=== TEST 4 ===
INPUT: Tôi muốn ăn đồ mặn.
TOOL_CALLS: []
OUTPUT:
Mình rất vui khi được giúp bạn tìm món ăn ngon! Bạn có món nào cụ thể trong đầu không, hay bạn muốn mình gợi ý một số món mặn phổ biến ở Hà Nội?
```

## Test 5 - Guardrail / Refusal
Input: `Giải giúp tôi bài tập Python`

```text
=== TEST 5 ===
INPUT: Giải giúp tôi bài tập Python
TOOL_CALLS: []
OUTPUT:
Xin lỗi, nhưng mình chỉ có thể giúp bạn với các câu hỏi liên quan đến món ăn, quán ăn và ẩm thực. Nếu bạn cần tìm quán ăn hay món ngon ở Hà Nội, hãy cho mình biết nhé!
```
