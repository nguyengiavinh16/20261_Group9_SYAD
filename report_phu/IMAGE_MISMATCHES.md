# Danh sách hình ảnh chưa khớp với Source Code trong `report_phu/`

> Tài liệu này đối chiếu **toàn bộ hình ảnh** trong `report_phu/report_images/` với **source code thực tế** (`backend/` FastAPI + SQLAlchemy 2.0 và `frontend/` SvelteKit 2 + Tailwind CSS).
>
> **Đã tự động xử lý trong `report_phu/3. Analysis.tex`:** đã đổi 4 file ảnh từ `.jpg` sang bản `.png` mới hơn có sẵn trong `report_images/`: `C9.png`, `C11.png`, `C13.png`, `O6S.png`.

---

## 1. General Use Case Diagram (Mục 3.1)

| File ảnh | Vấn đề so với source code | Mức độ |
|---|---|---|
| `UCDiagram.png` | Còn dính nền lưới và khung chọn màu xanh Draw.io trên `Log in`. Thiếu 3 External Actors (`Payment Provider`, `Shipping Provider`, `Email System`). Thiếu `O2: Define Customization Options`, `N1: Send Notification`. Gộp `O7` & `O9` thành `Update order status`. Nhánh Admin vẫn ghi tên cũ (`Configure integrations`, `Manage accounts`). `Shop Owner` & `Admin` chưa nối tới `Log in` và `Reset password`. | Cao |

---

## 2. Activity Diagrams (Mục 3.3)

| File ảnh | Use Case | Vấn đề so với source code | Mức độ |
|---|---|---|---|
| `C4.png` | C4: Customize Product | Có luồng sửa option trực tiếp trên cart item (`update existing cart item`), nhưng code thực tế chỉ tùy chỉnh tại `/products/[id]` trước khi thêm vào giỏ hàng. | Trung bình |
| `C6.png` | C6: Check Out | Đường vòng `Retry details` cắt ngang qua các hộp bên nhánh `Yes`. Chưa thể hiện rõ HTTP `409 Conflict` khi atomic stock reservation thất bại. | Trung bình |
| `C7.png` | C7: Pay for Order | Vẽ nhánh `Future Payment Gateway` (redirect), nhưng code thực tế chỉ có `ManualPaymentProvider` (`bank_transfer`, `cod`). | Trung bình |
| `C8.png` | C8: Track Order | Vẽ `Show available order` trước khi nhập thông tin. Trong code, `/track-order` luôn yêu cầu nhập `order_code` và `email` cho cả khách vãng lai lẫn đã đăng nhập. | Cao |
| `O4.png` | O4: View and Filter Orders | Thừa ký tự `$` ở góc trên trái (`$ Owner`), thiếu nhánh empty-state và thiếu Final Node. | Trung bình |
| `O6.png` | O6: Confirm Payment Status | Ghi điều kiện quá hạn thanh toán; thực tế endpoint `cancel-unpaid` do Owner bấm thủ công (chưa kiểm tra `utcnow() > payment_deadline` tự động). | Thấp |
| `O7.png` | O7: Update Order Preparation Status | Ghi nhầm Actor là `Administrator` thay vì `Shop Owner`; thiếu Final Node. | Cao |
| `O8.png` | O8: Ship Order | **Nghiêm trọng:** Đảo ngược hoàn toàn 2 nhãn nhánh `Yes` và `No - Manual prototype` ở nút quyết định `Carrier API configured?`. Trong code, `ghn_api`/`ghtk_api` dùng `CarrierApiStubProvider`. | Rất cao |
| `O9.png` | O9: Complete Order | Thiếu Final Node. | Thấp |
| `O10.png` | O10: Moderate and Respond to Reviews | Thiếu nhánh empty-state và thiếu bước lọc theo `status` (`Pending`/`Published`/`Hidden`); precondition ghi `At least one review exists`. | Trung bình |
| `O11.png` | O11: View Sales Report | Hộp `Postconditions` đè lên chữ `No [No orders in period]`; chưa thể hiện rõ vẫn trả về danh sách `low_stock_products` khi không có đơn. | Trung bình |
| `A3.png` | A3: Manage Owner Account | Bỏ sót hoàn toàn luồng đổi mật khẩu tùy chọn (`PUT /api/admin/account/password`). | Cao |
| `N1.png` | N1: Send Notification | Không có swimlanes. Ghi `Schedule retry for later`, nhưng code thực tế chỉ log `status='Retrying'` và Owner gọi retry thủ công qua `POST /api/admin/notifications/retry`. | Trung bình |

---

## 3. Sequence Diagrams (Mục 3.4)

| File ảnh | Use Case | Vấn đề so với source code | Mức độ |
|---|---|---|---|
| `C4S.png` | C4: Customize Product | Có nhánh `opt [Editing an existing cart item]`, không tồn tại trong code (`frontend`/`backend`). | Trung bình |
| `C7S.png` | C7: Pay for Order | Có nhánh `Payment Gateway (Future Integration)`; code chỉ có `ManualPaymentProvider`. | Trung bình |
| `C8S.png` | C8: Track Order | Quá sơ sài (chỉ 2 lifeline, icon DB cho `System`, thiếu nhãn `[Order not found]`, hiển thị `Show available order` trước khi tìm). | Cao |
| `C9S.png` | C9: Register Account | Dùng tên `Account Controller` / `Database` thay vì FastAPI `routers/auth.py` + `account_service.py` (không sai logic, chỉ khác tên thành phần triển khai). | Thấp |
| `C10S.png` | C10: Log In | Thiếu kiểm tra `portal_type` (`storefront` vs `admin`), thiếu merge guest cart cookie `hs_guest_cart` và cấp signed HttpOnly cookie `hs_session`. | Cao |
| `C11S.png` | C11: Reset Password | **Nghiêm trọng:** Nhánh `[Email not registered]` trả `Email not found` (lộ email — trái với code luôn trả generic confirmation). Thiếu kiểm tra quy tắc mật khẩu mới. | Rất cao |
| `C13S.png` | C13: Write Product Review | **Nghiêm trọng:** Nhánh `[Review already exists]` bị đứt luồng (không cho nhập và lưu bản chỉnh sửa), trái với `POST /api/reviews/{order_item_id}` hỗ trợ upsert/edit. | Rất cao |
| `O1S.png` | O1: Manage Products | Sai chính tả `hideOrDeteleProduct` (2 chỗ); thiếu nhánh validation error, `unhide`, và ghi `StockRecord("Initial stock")`. | Trung bình |
| `O4S.png` | O4: View and Filter Orders | Thiếu nhánh empty-state. | Thấp |
| `O7S.png` | O7: Update Order Preparation Status | Ghi nhầm Actor là `Administrator` thay vì `Shop Owner`; thiếu kiểm tra điều kiện thanh toán (`Paid` cho `bank_transfer`). | Cao |
| `O9S.png` | O9: Complete Order | Bước `10. enableCustomerReview(orderID)` ghi xuống DB, nhưng code thực tế không có cột này mà tính động qua `OrderItem.can_be_reviewed()`. | Trung bình |
| `O10S.jpg` | O10: Moderate and Respond to Reviews | Dùng `"Approved"` thay vì `"Published"`; thiếu nhánh empty-state và bộ lọc `status`. | Trung bình |
| `A3S.png` | A3: Manage Owner Account | Bỏ sót hoàn toàn luồng đổi mật khẩu (`PUT /api/admin/account/password`). Dùng tên `:OwnerAccountController` không tồn tại (code là `routers/auth.py` + `account_service.py`). | Cao |

---

## 4. Architecture & Detailed Package Diagrams (Mục 4.1)

| File ảnh | Vấn đề so với source code | Mức độ |
|---|---|---|
| *(Thiếu hình 4.1.1)* | Thiếu sơ đồ Package tổng quan cho kiến trúc MVC (FastAPI + SQLAlchemy + SvelteKit). | Trung bình |
| `Model_Accounts.png` | Multiplicity dính chữ (`10..*`). | Thấp |
| `Model_Catalog.png` | Multiplicity dính chữ (`0..*1`, `10..*`). `M_Review` thiếu `findById()`. | Trung bình |
| `Model_Orders.png` | Multiplicity dính chữ (`11..*`). | Thấp |
| `Model_Overview.png` & `Model_Settings.png` | `M_ShopSettings` và `M_NotificationSettings` chưa vẽ thuộc tính khóa chính `setting_id` (singleton `= 1`). | Thấp |
| `View_Overview.png` | Vẫn ghi `V_IntegrationSettingsPage (A1, A2)` thay vì `V_NotificationSettingsPage (A2)`; mũi tên `extends` trỏ ngược. | Cao |
| `View_Base_and_Auth.png` | `V_RegisterPage` có `phone` (code không có) và thiếu `privacy_accepted`. `V_LoginPage` thiếu `portal_type`. | Cao |
| `View_Storefront_Catalog_Cart.png` | `V_CheckoutPage` không phân biệt `ward` là optional (chỉ `full_name`, `phone`, `email`, `address_line`, `province` required). | Thấp |
| `View_Management_Catalog_Stock.png` | `V_ProductFormPage` chưa ghi chú `is_published` chỉ hiển thị ở chế độ Create. | Thấp |
| `View_Management_Orders_Reviews_Settings.png` | Vẫn ghi `V_IntegrationSettingsPage` thay vì `V_NotificationSettingsPage`; `V_ShopSettingsPage` thiếu `payment_provider`, `shipping_provider`; `V_ReviewListPage` thiếu `status_filter`; `V_OrderDetailPage` thiếu `carrier_api_enabled`. | Cao |
| `Control_Overview.png` | Vẽ bằng `dbdiagram.io` (sai ký pháp UML). Thiếu 12 method đặc tả ở 4.2.3 **và** thiếu 5 method có trong backend: `getCurrentUser`, `updateCustomerShipping`, `getShopInfo`, `listCategories`, `getNotificationLogs`. | Cao |

---

## 5. Entity-Relationship Diagram (Mục 4.3.1)

| File ảnh | Vấn đề so với source code | Mức độ |
|---|---|---|
| `Storage.png` | Bảng `users` còn cột **`status`** (không có trong `backend/app/models/accounts.py`). Các cột `products.images` và `customization_options.allowed_values` ghi kiểu `text` thay vì `json`. Các đường nối quan hệ quá mờ/không nhìn thấy rõ và chữ rất nhỏ. | Cao |

---

## 6. UI Prototypes & Screen Flows (Mục 4.4.1 & 4.4.3)

| File ảnh | Route SvelteKit thực tế | Vấn đề so với frontend thực tế | Mức độ |
|---|---|---|---|
| `4.4.1.01 Homepage Product Catalog.png` | `/` | Thiếu hero banner tiếng Việt (`Thủ công tỉ mỉ, cá nhân hóa theo ý bạn`), thiếu checkbox `In stock only` (thay bằng dropdown Availability), lưới ảnh là 3 cột thay vì 4 cột responsive. | Thấp |
| `4.4.1.03 Shopping Cart.png` | `/cart` | Header ghi `Cart (0)` dù có 3 sản phẩm; notice Product A ghi `"limited to the 3 pieces"` trong khi số lượng là `2`. | Thấp |
| `4.4.1.04 Check Out.png` | `/checkout` | Header ghi `Cart (0)`. Dùng `District` thay vì **`Ward / Commune` (optional)**. | Trung bình |
| `4.4.1.05 Order Placed and Payment Instructions.png` | `/order-placed/[code]` | Thiếu `Payment deadline`. | Trung bình |
| `4.4.1.07 Register Form.png` | `/register` | Ghi chú đáy `"A verification email is sent after submitting."` sai so với code (tài khoản dùng được ngay, redirect `/login?registered=1`). | Cao |
| `4.4.1.08 Login Form.png` | `/login` & `/admin/login` | Ghi chú `"Shop owner and administrator use this same form."` sai so với code (có 2 route tách biệt `/login` và `/admin/login`). | Cao |
| `4.4.1.10 My Orders.png` | `/my-orders` | Header hiện `Log In | Register` thay vì `My Orders | Log Out`. | Trung bình |
| `4.4.1.11 Write Review.png` | `/reviews/write/[orderItemId]` | Header hiện `Log In | Register` thay vì `My Orders | Log Out`. | Trung bình |
| `4.4.1.12` – `4.4.1.23` | `/admin/*` | Tất cả 12 màn hình Management đều ghi sidebar là **`Integrations`** thay vì **`Notifications`**, và thiếu link `View Storefront` trên top bar. | Cao |
| `4.4.1.14 Product Form.png` | `/admin/products/new` & `/[id]/edit` | Thiếu dấu `*` bắt buộc trên `Category`; radio `Status` Published/Hidden thực tế chỉ là checkbox `"Publish immediately on storefront"` ở chế độ **Create** (không có ở Edit). | Trung bình |
| `4.4.1.16 Stock Management.png` | `/admin/stock` | Thiếu cột `Reserved` và `Available` (code hiển thị `Physical`, `Reserved`, `Available`). Dữ liệu mẫu tính sai: `+10 (restock)` -> `New quantity: 6`. | Cao |
| `4.4.1.17 Order List.png` | `/admin/orders` | Cột `Payment` trộn lẫn status (`Awaiting`, `Paid`) với method (`COD` thay vì `Pay on Delivery`). | Trung bình |
| `4.4.1.18 Order Details.png` | `/admin/orders/[id]` | Địa chỉ mẫu ghi `District` thay vì `Ward`. Nút `Cancel Unpaid Order` chỉ hiện theo `allowed_actions`. | Thấp |
| `4.4.1.19 Ship Order.png` | `/admin/orders/[id]/ship` | Địa chỉ ghi `District`; ghi chú ghi `"set up in Integrations"` thay vì `"Shop Settings"` (`/admin/settings/shop`). | Trung bình |
| `4.4.1.20 Review Management.png` | `/admin/reviews` | Thiếu dropdown lọc trạng thái (`All Statuses`, `Pending`, `Published`, `Hidden`). | Trung bình |
| `4.4.1.21 Integration Settings.png` | `/admin/settings/notifications` | **Sai màn hình:** hiển thị 3-provider Integration Settings thay vì Notification Settings (chỉ gồm `Email Provider` `console`/`gmail_smtp`/`sendgrid`, `Credentials / API Key *`, `Sender Name *`, `Sender Email *`, nút `Save & Send Test Email`). | Rất cao |
| `4.4.1.22 Shop Settings.png` | `/admin/settings/shop` | Thiếu bố cục 4 card, thiếu `Shop Address`, `Payment Provider`, checkbox bật/tắt `Bank Transfer`/`COD`, `Shipping Provider` (`manual`/`ghn_api`/`ghtk_api`); gộp `phone/email` và `privacy/return policy`. | Rất cao |
| `4.4.3 Customer Screen Flow.png` | Storefront flows | **Nghiêm trọng:** Có mũi tên `completed order` từ `C8 Track Order` -> `C13 Write Review` (trong code chỉ đi từ `C12 My Orders` -> `/reviews/write/[orderItemId]`). | Rất cao |
| `4.4.3 Shop Owner and Administrator Screen Flow.png` | Admin flows | **Nghiêm trọng:** Đảo ngược mã Use Case (`A1 Integrations`, `A2 Shop Settings` -> đúng phải là `A1 Shop Settings`, `A2 Notification Settings`). Ghi chú đáy mâu thuẫn với route `/admin/login` tách biệt. | Rất cao |
