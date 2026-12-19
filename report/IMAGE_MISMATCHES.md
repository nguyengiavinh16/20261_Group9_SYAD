# Danh sách hình ảnh chưa khớp trong `report/`

> Tài liệu này đối chiếu hình ảnh trong `report/report_images/` với phần chữ/bảng của `report/` sau khi đã chuẩn hóa nhất quán nội bộ (lấy **Mục 3.2 Use Case Details** và **Mục 4.2 Class Specifications** làm chuẩn, **không** đối chiếu với source code).
>
> **Đã tự động xử lý trong `report/3. Analysis.tex`:** đã đổi 4 file ảnh từ `.jpg` sang bản `.png` đã sửa sẵn trong `report_images/`: `C9.png`, `C11.png`, `C13.png`, `O6S.png`.

---

## 1. General Use Case Diagram (Mục 3.1)

| File ảnh | Vấn đề cần sửa | Mức độ |
|---|---|---|
| `UCDiagram.png` | Còn dính nền lưới (grid) và khung chọn màu xanh + nút xoay Draw.io trên Use Case `Log in`. Thiếu 3 External Actors (`Payment Provider`, `Shipping Provider`, `Email System`). Thiếu Use Case `O2: Define Customization Options` và `N1: Send Notification`. Gộp `O7` và `O9` thành `Update order status`. Tên nhánh Admin còn cũ (`Configure integrations`, `Manage accounts`). `Shop Owner` và `Admin` chưa nối tới `Log in` và `Reset password` dù C10/C11 có cả hai actor này. | Cao |

---

## 2. Activity Diagrams (Mục 3.3)

| File ảnh | Use Case | Vấn đề cần sửa | Mức độ |
|---|---|---|---|
| `C6.png` | C6: Check Out | Đường vòng `Retry details` chạy cắt ngang xuyên qua các hộp hành động ở nhánh `Yes`. | Trung bình |
| `C8.png` | C8: Track Order | Vẽ `Show available order` trước khi khách nhập thông tin tìm kiếm (sai với khách vãng lai). Phong cách vẽ không đồng bộ với các sơ đồ khác. | Cao |
| `O4.png` | O4: View and Filter Orders | Thừa ký tự `$` ở góc trên bên trái (`$ Owner`). Thiếu nhánh empty-state (`4.2`) và thiếu Final Node (điểm kết thúc). | Trung bình |
| `O7.png` | O7: Update Order Preparation Status | Ghi nhầm Actor là `Administrator` thay vì `Shop Owner`. Thiếu Final Node. | Cao |
| `O8.png` | O8: Ship Order | **Nghiêm trọng:** Nhãn quyết định `Carrier API configured?` bị đảo ngược hoàn toàn: nhánh `Yes` lại trỏ sang Shop Owner nhập tay, nhánh `No - Manual prototype` lại trỏ sang Shipping Provider tạo vận đơn API. | Rất cao |
| `O9.png` | O9: Complete Order | Thiếu Final Node (điểm kết thúc). | Thấp |
| `O10.png` | O10: Moderate and Respond to Reviews | Thiếu nhánh empty-state (`2.2`); precondition ghi `At least one review exists` không khớp với Use Case O10. | Trung bình |
| `O11.png` | O11: View Sales Report | Hộp `Postconditions` vẽ đè lên chữ `No [No orders in period]`. Nhánh `No` chưa ghi rõ vẫn hiển thị danh sách sản phẩm tồn kho thấp. | Trung bình |
| `A3.png` | A3: Manage Owner Account | Bỏ sót hoàn toàn luồng đổi mật khẩu tùy chọn (bước 3–5 trong Use Case A3). | Cao |
| `N1.png` | N1: Send Notification | Không có swimlanes phân biệt `System` và `Email System`. | Thấp |

---

## 3. Sequence Diagrams (Mục 3.4)

| File ảnh | Use Case | Vấn đề cần sửa | Mức độ |
|---|---|---|---|
| `C8S.png` | C8: Track Order | Quá sơ sài: chỉ có 2 lifeline (`Customer`, `System` dùng icon Database), hiển thị `Show available order` trước khi nhập mã đơn, và nhánh `else` thiếu nhãn `[Order not found]`. | Cao |
| `C10S.png` | C10: Log In | Thiếu kiểm tra `portal_type` / phân quyền cổng đăng nhập (`storefront` vs `admin`). | Cao |
| `C11S.png` | C11: Reset Password | **Nghiêm trọng:** Nhánh `[Email not registered]` trả về `Email not found` và hiển thị lỗi — vi phạm yêu cầu chống account enumeration ở Use Case C11 bước 5.2 và `V_ResetPasswordPage`. Thiếu bước validate quy tắc mật khẩu mới & confirm password. | Rất cao |
| `C13S.png` | C13: Write Product Review | **Nghiêm trọng:** Nhánh `[Review already exists]` chỉ `Offer to edit review` rồi kết thúc, toàn bộ luồng nhập rating/comment, submit và lưu bị nhét trong nhánh `[No existing review]`, làm đứt luồng chỉnh sửa đánh giá. | Rất cao |
| `O1S.png` | O1: Manage Products | Sai chính tả hàm `hideOrDeteleProduct` (2 chỗ). Thiếu nhánh validation thất bại (`6.1`), thiếu hành động `unhide`, thiếu ghi `initial stock` vào stock history. | Trung bình |
| `O4S.png` | O4: View and Filter Orders | Thiếu nhánh empty-state khi bộ lọc không có đơn hàng khớp (`4.2`). | Thấp |
| `O7S.png` | O7: Update Order Preparation Status | Ghi nhầm Actor là `Administrator` thay vì `Shop Owner`. Thiếu bước kiểm tra trạng thái thanh toán (`Paid` cho bank transfer hoặc `COD`). | Cao |
| `O10S.jpg` | O10: Moderate and Respond to Reviews | Dùng trạng thái `"Approved"` thay vì `"Published"` (trái với Model/DB/Use Case). Thiếu nhánh empty-state (`2.2`). | Trung bình |
| `A3S.png` | A3: Manage Owner Account | Bỏ sót hoàn toàn luồng đổi mật khẩu tùy chọn. Dùng tên lớp `:OwnerAccountController` không tồn tại (trong Design là `C_AccountController`). | Cao |

---

## 4. Architecture & Detailed Package Diagrams (Mục 4.1)

| File ảnh | Vấn đề cần sửa | Mức độ |
|---|---|---|
| *(Thiếu hình 4.1.1)* | Mục 4.1.1 (`Package Diagram`) chưa có hình Package Diagram tổng quan cho 3 package `Model`, `View`, `Control` (đã thêm câu dẫn chuyển tiếp sang Mục 4.1.2). | Trung bình |
| `Model_Accounts.png` | Multiplicity bị dính chữ: `10..*` (cần tách thành `1` và `0..*`). | Thấp |
| `Model_Catalog.png` | Multiplicity bị dính chữ: `0..*1`, `10..*`. Class `M_Review` thiếu phương thức `findById()` (có ở Bảng 64). | Trung bình |
| `Model_Orders.png` | Multiplicity bị dính chữ: `11..*`. | Thấp |
| `View_Overview.png` | Vẫn ghi tên lớp cũ `V_IntegrationSettingsPage (A1, A2)` thay vì `V_NotificationSettingsPage (A2)`. Hai mũi tên `extends` trỏ ngược chiều kế thừa UML. | Cao |
| `View_Base_and_Auth.png` | `V_RegisterPage` có thuộc tính `phone` và thiếu `privacy_accepted` (ngược với Bảng 95 & 4.4.2.7). `V_LoginPage` thiếu thuộc tính `portal_type` (có ở Bảng 97). | Cao |
| `View_Management_Orders_Reviews_Settings.png` | Vẫn vẽ lớp cũ `V_IntegrationSettingsPage` thay vì `V_NotificationSettingsPage` (Bảng 123–124). `V_ShopSettingsPage` thiếu `payment_provider` và `shipping_provider` (Bảng 125). | Cao |
| `Control_Overview.png` | Vẽ bằng `dbdiagram.io` (sai ký pháp UML Class Diagram, không có mũi tên quan hệ giữa các class). Thiếu 12 phương thức đã đặc tả ở 4.2.3 (`getOwnerProfile`, `changeOwnerPassword`, `getProductForEdit`, `uploadProductImage`, `getCustomizationOptions`, `deleteCustomizationOption`, `getStockList`, `getCustomerOrderDetails`, `getOrderDetails`, `createShipmentViaApi`, `getReviewFormData`, `getReviewDetails`). Sai kiểu trả về ở `C_CatalogController` (`list<M_Product>` thay vì `dict` có phân trang). | Cao |

---

## 5. Entity-Relationship Diagram (Mục 4.3.1)

| File ảnh | Vấn đề cần sửa | Mức độ |
|---|---|---|
| `Storage.png` | Bảng `users` trong ảnh vẫn còn cột **`status`** (mâu thuẫn với Use Case C9, `M_User`, Bảng 156 và Mục 5.2 Future Work). Các đường nối quan hệ (crow's foot) giữa 18 bảng quá mờ/không nhìn rõ và chữ rất nhỏ. | Cao |

---

## 6. UI Prototypes & Screen Flows (Mục 4.4.1 & 4.4.3)

| File ảnh | Màn hình / Sơ đồ | Vấn đề cần sửa | Mức độ |
|---|---|---|---|
| `4.4.1.03 Shopping Cart.png` | Shopping Cart | Header ghi `Cart (0)` dù có 3 sản phẩm. Product A có số lượng `2` nhưng thông báo bên dưới ghi `"limited to the 3 pieces in stock"`. | Thấp |
| `4.4.1.04 Check Out.png` | Check Out | Header ghi `Cart (0)`. Địa chỉ dùng `District` thay vì `Ward / Commune` (không khớp `M_Customer`, `customers`, `V_CheckoutPage` và 4.4.2.4). | Trung bình |
| `4.4.1.05 Order Placed and Payment Instructions.png` | Order Placed | Thiếu trường `Payment deadline` (có ở C7 và Bảng 92 / 4.4.2.5). | Trung bình |
| `4.4.1.07 Register Form.png` | Register Form | Ghi chú đáy form `"A verification email is sent after submitting."` mâu thuẫn với C9 (không xác thực email ở bản prototype) và Mục 5.2. | Cao |
| `4.4.1.08 Login Form.png` | Login Form | Ghi chú `"Shop owner and administrator use this same form."` mâu thuẫn với yêu cầu route đăng nhập admin riêng (C10, Bảng 97, 4.4.2.8). | Cao |
| `4.4.1.10 My Orders.png` | My Orders | Là trang đã đăng nhập nhưng header vẫn hiện `Log In | Register` thay vì `My Orders | Log Out` (Bảng 78). | Trung bình |
| `4.4.1.11 Write Review.png` | Write Review | Là trang đã đăng nhập nhưng header vẫn hiện `Log In | Register` thay vì `My Orders | Log Out` (Bảng 78). | Trung bình |
| `4.4.1.12` – `4.4.1.23` | Tất cả 12 màn hình Management | Thanh sidebar bên trái đều ghi **`Integrations`** thay vì **`Notifications`** (Bảng 79–80, Bảng 185). | Cao |
| `4.4.1.16 Stock Management.png` | Stock Management | Thiếu cột `Reserved quantity` và `Available stock` (Use Case O3, 4.4.2.16). Lỗi tính toán dữ liệu mẫu: dòng `+10 (restock)` nhưng `New quantity` lại bằng `6`. | Cao |
| `4.4.1.17 Order List.png` | Order List | Cột `Payment` trộn lẫn trạng thái (`Awaiting`, `Paid`) với phương thức (`COD` thay vì `Pay on Delivery`). | Trung bình |
| `4.4.1.18 Order Details.png` | Order Details | Địa chỉ mẫu ghi `Street, District, City` thay vì `Ward / Commune`. | Thấp |
| `4.4.1.19 Ship Order.png` | Ship Order | Địa chỉ ghi `District` thay vì `Ward`. Ghi chú ghi `"set up in Integrations"` thay vì `"Shop Settings"` (Bảng 120, 193). | Trung bình |
| `4.4.1.21 Integration Settings.png` | Notification Settings | Tiêu đề/caption là `Notification Settings` nhưng ảnh bên trong vẫn là màn hình `Integration Settings` (có cả Payment, Shipping, Notification provider) và thiếu `Sender name`, `Sender email` (A2, Bảng 123–124, 4.4.2.21). | Rất cao |
| `4.4.1.22 Shop Settings.png` | Shop Settings | Thiếu `Shop address`, `Payment provider`, checkbox bật/tắt `Bank transfer` và `COD`, `Shipping provider`. Gộp chung `Contact phone / email` và gộp `Policy texts` thành 1 ô (khác 17 trường ở Bảng 125 & 4.4.2.22). | Rất cao |
| `4.4.3 Customer Screen Flow.png` | Customer Screen Flow | **Nghiêm trọng:** Có mũi tên `completed order` từ `C8 Track Order` trỏ xuống `C13 Write Review`. Khách vãng lai không thể review; C13 chỉ đi từ `C12 My Orders`. | Rất cao |
| `4.4.3 Shop Owner and Administrator Screen Flow.png` | Shop Owner & Admin Screen Flow | **Nghiêm trọng:** Đảo ngược mã Use Case và tên cũ (`A1 Integrations`, `A2 Shop Settings` — đúng phải là `A1 Shop Settings`, `A2 Notification Settings`). Ghi chú đáy ảnh `"Log In is the same form used by customers..."` mâu thuẫn với đoạn văn ngay phía trên (separate secure admin login route). | Rất cao |
