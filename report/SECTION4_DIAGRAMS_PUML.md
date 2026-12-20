# Mã PlantUML cho các hình cần bổ sung / sửa ở Mục 4 (`report/4. Design.tex`)

> Tài liệu này chứa mã PlantUML (`.puml`) chuẩn hóa cho toàn bộ **10 hình** cần thêm mới hoặc vẽ lại ở **Mục 4.1 (Architecture & Detailed Package Diagrams)** và **Mục 4.4.3 (Screen Flows)**, đối chiếu trực tiếp với **Mục 4.2 Class Specification Design** và **Mục 4.4.2 Interface Specification** trong [4. Design.tex](4. Design.tex).

## Cách render ra ảnh PNG sắc nét

- **Trực tuyến:** Dán từng khối code vào https://www.plantuml.com/plantuml/uml/ (hoặc https://kroki.io/), chọn xuất **PNG** hoặc **SVG**.
- **VS Code:** Cài extension **PlantUML**, lưu từng khối thành file `.puml`, nhấn `Alt+D` để xem trước và chạy `PlantUML: Export Current Diagram` (`png` hoặc `svg`).
- **CLI (nếu đã cài `plantuml` + Java):**
  ```powershell
  plantuml -tpng -Sdpi=300 ten_file.puml
  ```

---

## 1. `MVC_Package_Diagram.png` (Mục 4.1.1 — Mới, còn thiếu)

> Chèn vào Mục 4.1.1 trong [4. Design.tex](4. Design.tex) ngay sau câu chuyển tiếp (dòng 13), ví dụ:
> ```latex
> \begin{figure}[H]
>   \centering
>   \includegraphics[width=0.95\textwidth,height=0.75\textheight,keepaspectratio]{report_images/MVC_Package_Diagram.png}
>   \caption{High-level MVC Package Diagram}
>   \label{fig:mvc-package-diagram}
> \end{figure}
> ```

```plantuml
@startuml MVC_Package_Diagram
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam packageStyle folder
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam nodesep 55
skinparam ranksep 65

skinparam package {
  BorderThickness 1.4
  FontStyle bold
}

skinparam component {
  RoundCorner 4
  BorderThickness 1.0
}

package "View" as V #EAF6EC {
  component "Base & Auth\n(V_Page, V_CustomerPage,\nV_ManagementPage, V_OrderStatusBar,\nRegister, Login, ResetPassword)" as V1 #FFFFFF
  component "Storefront Catalog & Cart\n(V_HomePage, V_ProductDetailPage,\nV_CartPage, V_CheckoutPage,\nV_OrderPlacedPage)" as V2 #FFFFFF
  component "Customer Orders & Reviews\n(V_TrackOrderPage, V_MyOrdersPage,\nV_WriteReviewPage)" as V3 #FFFFFF
  component "Management Catalog & Stock\n(V_DashboardPage, V_ProductListPage,\nV_ProductFormPage,\nV_CustomizationOptionsPage, V_StockPage)" as V4 #FFFFFF
  component "Management Orders, Reviews & Settings\n(V_OrderListPage, V_OrderDetailPage,\nV_ShipOrderPage, V_ReviewListPage,\nV_NotificationSettingsPage,\nV_ShopSettingsPage, V_OwnerAccountPage)" as V5 #FFFFFF
}

package "Control" as C #F5EAF9 {
  component "Auth & Account\n(C_AccountController)" as C1 #FFFFFF
  component "Catalog & Cart\n(C_CatalogController,\nC_CartController)" as C2 #FFFFFF
  component "Product & Stock\n(C_ProductController,\nC_StockController)" as C3 #FFFFFF
  component "Order, Payment & Shipment\n(C_OrderController, C_PaymentController,\nC_ShipmentController)" as C4 #FFFFFF
  component "Review, Report & Settings\n(C_ReviewController, C_ReportController,\nC_ShopSettingsController,\nC_NotificationController)" as C5 #FFFFFF
}

package "Model" as M #EBF2FC {
  component "Accounts\n(M_User, M_Customer,\nM_PasswordResetToken)" as M1 #FFFFFF
  component "Catalog & Reviews\n(M_Category, M_Product,\nM_CustomizationOption,\nM_StockRecord, M_Review)" as M2 #FFFFFF
  component "Cart\n(M_Cart, M_CartItem,\nM_SelectedOption)" as M3 #FFFFFF
  component "Orders\n(M_Order, M_OrderItem,\nM_Payment, M_Shipment)" as M4 #FFFFFF
  component "Settings & Logs\n(M_ShopSettings,\nM_NotificationSettings,\nM_NotificationLog)" as M5 #FFFFFF
}

V1 -[hidden]right- V2
V2 -[hidden]right- V3
V1 -[hidden]down- V4
V4 -[hidden]right- V5

C1 -[hidden]right- C2
C2 -[hidden]right- C3
C1 -[hidden]down- C4
C4 -[hidden]right- C5

M1 -[hidden]right- M2
M2 -[hidden]right- M3
M1 -[hidden]down- M4
M4 -[hidden]right- M5

V ..> C : <<use>>\nuser actions
C ..> V : <<use>>\nupdates UI
C ..> M : <<use>>\nqueries & updates
V ..> M : <<use>>\nreads display entities

@enduml
```

---

## 2. `Model_Accounts.png` (Mục 4.1.2 — Sửa dính chữ `10..*`)

```plantuml
@startuml Model_Accounts
hide circle
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam nodesep 90
skinparam ranksep 60
skinparam classAttributeIconSize 0

skinparam class {
  BackgroundColor #EBF2FC
  HeaderBackgroundColor #C9DAF8
  BorderColor #3C6EB4
  BorderThickness 1.3
  FontColor #000000
}

class M_User {
  user_id
  full_name
  email
  phone
  password_hash
  role
  created_at
  --
  save()
  findById()
  findByEmail()
  checkPassword()
  setPassword()
  updateProfile()
}

class M_PasswordResetToken {
  token_id
  user_id
  token_hash
  expires_at
  used
  --
  save()
  create()
  findByToken()
  isValid()
  markUsed()
}

class M_Customer {
  address_line
  ward
  province
  --
  getShippingDetails()
  updateShippingDetails()
}

M_User "1" --- "0..*" M_PasswordResetToken
M_Customer -up-|> M_User

@enduml
```

---

## 3. `Model_Catalog.png` (Mục 4.1.2 — Sửa dính chữ `0..*1`, `10..*` và bổ sung `findById()` ở `M_Review`)

```plantuml
@startuml Model_Catalog
hide circle
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam nodesep 95
skinparam ranksep 65
skinparam classAttributeIconSize 0

skinparam class {
  BackgroundColor #EAF6EC
  HeaderBackgroundColor #B7DFC0
  BorderColor #2E7D32
  BorderThickness 1.3
  FontColor #000000
}

class M_Category {
  category_id
  name
  description
  --
  save()
  delete()
  findAll()
  getProducts()
}

class M_Product {
  product_id
  category_id
  name
  description
  price
  images
  lead_time_days
  stock
  reserved_quantity
  is_published
  created_at
  --
  save()
  updateDetails()
  hide()
  publish()
  delete()
  findById()
  search()
  findAll()
  getAvailableStock()
  isInStock()
  reserveStock()
  releaseStock()
  deductReservedStock()
  adjustStock()
  isLowStock()
  findLowStock()
  getCustomizationOptions()
  getPublishedReviews()
  getAverageRating()
}

class M_CustomizationOption {
  option_id
  product_id
  name
  type
  allowed_values
  max_length
  surcharge
  is_required
  --
  save()
  updateDetails()
  delete()
  findByProduct()
  validateValue()
}

class M_Review {
  review_id
  product_id
  customer_id
  order_item_id
  rating
  comment
  status
  reply
  created_at
  replied_at
  --
  save()
  setContent()
  findById()
  findByOrderItem()
  findByProduct()
  findByStatus()
  approve()
  hide()
  addReply()
}

class M_StockRecord {
  record_id
  product_id
  change
  stock_after
  reason
  created_at
  --
  save()
  findByProduct()
}

M_Category "1" -- "0..*" M_Product
M_CustomizationOption "0..*" ---* "1" M_Product
M_Product "1" --- "0..*" M_Review
M_Product "1" *-- "0..*" M_StockRecord

@enduml
```

---

## 4. `Model_Orders.png` (Mục 4.1.2 — Sửa dính chữ `11..*`)

```plantuml
@startuml Model_Orders
hide circle
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam nodesep 95
skinparam ranksep 65
skinparam classAttributeIconSize 0

skinparam class {
  BackgroundColor #F5EAF9
  HeaderBackgroundColor #DEC2E8
  BorderColor #7B3FA0
  BorderThickness 1.3
  FontColor #000000
}

class M_Order {
  order_id
  order_code
  customer_id
  recipient_name
  phone
  email
  shipping_address
  status
  items_total
  shipping_fee
  total
  payment_deadline
  rejection_reason
  created_at
  completed_at
  --
  save()
  createFromCart()
  generateOrderCode()
  findById()
  findByCode()
  findByCustomer()
  filter()
  countOrders()
  getRevenue()
  confirm()
  reject()
  startPreparation()
  markShipped()
  complete()
  cancel()
  canChangeTo()
  getItems()
  getPayment()
  getShipment()
}

class M_Payment {
  payment_id
  order_id
  method
  status
  amount
  transfer_reference
  paid_at
  --
  save()
  findByOrder()
  markPaid()
  cancel()
  isPaid()
}

class M_OrderItem {
  order_item_id
  order_id
  product_id
  product_name
  unit_price
  quantity
  --
  getSelectedOptions()
  getSubtotal()
  canBeReviewed()
  findBestSellers()
}

class M_Shipment {
  shipment_id
  order_id
  carrier
  tracking_code
  shipped_at
  --
  save()
  findByOrder()
}

M_Payment "1" ---* "1" M_Order
M_Order "1" *--- "1..*" M_OrderItem
M_Order "1" *-- "0..1" M_Shipment

@enduml
```

---

## 5. `View_Overview.png` (Mục 4.1.2 — Đổi `V_IntegrationSettingsPage` thành `V_NotificationSettingsPage (A2)` và sửa chiều mũi tên kế thừa UML)

```plantuml
@startuml View_Overview
hide circle
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam nodesep 75
skinparam ranksep 60
skinparam classAttributeIconSize 0

abstract class V_Page #EBF2FC ##3C6EB4 {
  render()
}

abstract class V_CustomerPage #EBF2FC ##3C6EB4 {
  renderHeader()
  renderFooter()
}

abstract class V_ManagementPage #EBF2FC ##3C6EB4 {
  renderHeader()
  renderSidebar()
}

class "Customer\n(11 page classes)" as Customer #EAF6EC ##2E7D32 {
  V_HomePage (C1, C2)
  V_ProductDetailPage (C3, C4)
  V_CartPage (C5)
  V_CheckoutPage (C6)
  V_OrderPlacedPage (C7)
  V_TrackOrderPage (C8)
  V_RegisterPage (C9)
  V_LoginPage (C10)
  V_ResetPasswordPage (C11)
  V_MyOrdersPage (C12)
  V_WriteReviewPage (C13)
}

class "Management\n(12 page classes)" as Management #F5EAF9 ##7B3FA0 {
  V_DashboardPage (O11)
  V_ProductListPage (O1)
  V_ProductFormPage (O1)
  V_CustomizationOptionsPage (O2)
  V_StockPage (O3)
  V_OrderListPage (O4)
  V_OrderDetailPage (O5..O7, O9)
  V_ShipOrderPage (O8)
  V_ReviewListPage (O10)
  V_NotificationSettingsPage (A2)
  V_ShopSettingsPage (A1)
  V_OwnerAccountPage (A3)
}

class V_OrderStatusBar #EBF2FC ##3C6EB4 {
  show(status)
}

V_CustomerPage -up-|> V_Page
V_ManagementPage -up-|> V_Page
Customer -up-|> V_CustomerPage
Management -up-|> V_ManagementPage

Customer *-- V_OrderStatusBar : part of V_TrackOrderPage
Management *-- V_OrderStatusBar : part of V_OrderDetailPage

legend right
  |= Color |= Group |
  |<#EBF2FC>| Common |
  |<#EAF6EC>| Customer |
  |<#F5EAF9>| Management |
endlegend

@enduml
```

---

## 6. `View_Base_and_Auth.png` (Mục 4.1.2 — Sửa `V_RegisterPage` bỏ `phone` thêm `privacy_accepted`, sửa `V_LoginPage` thêm `portal_type`)

```plantuml
@startuml View_Base_and_Auth
hide circle
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam nodesep 60
skinparam ranksep 60

abstract class V_Page #EBF2FC ##3C6EB4 {
  - title
  - message
  - message_type
  --
  + {abstract} render()
  + showMessage(text, type)
  + showErrors(errors)
  + clearMessage()
  + navigateTo(page, params)
}

abstract class V_CustomerPage #EBF2FC ##3C6EB4 {
  - cart_item_count
  - is_logged_in
  - shop
  --
  + renderHeader()
  + renderFooter()
  + updateCartCount(count)
  + onNavigate(target)
  + onLogOut()
}

abstract class V_ManagementPage #EBF2FC ##3C6EB4 {
  - active_section
  --
  + renderHeader()
  + renderSidebar()
  + onSidebarClick(section)
  + onLogOut()
}

class V_RegisterPage #EAF6EC ##2E7D32 {
  - full_name
  - email
  - password
  - confirm_password
  - privacy_accepted
  --
  + onRegister()
  + showEmailTaken()
  + onLogIn()
}

class V_LoginPage #EAF6EC ##2E7D32 {
  - email
  - password
  - portal_type
  --
  + onLogIn()
  + onForgotPassword()
  + onRegister()
}

class V_ResetPasswordPage #EAF6EC ##2E7D32 {
  - step
  - email
  - token
  - new_password
  - confirm_password
  --
  + showRequestStep()
  + onSendResetLink()
  + showRequestSent()
  + showSetPasswordStep(token)
  + showLinkInvalid()
  + onUpdatePassword()
}

V_CustomerPage -up-|> V_Page
V_ManagementPage -up-|> V_Page
V_RegisterPage -up-|> V_CustomerPage
V_LoginPage -up-|> V_CustomerPage
V_ResetPasswordPage -up-|> V_CustomerPage

@enduml
```

---

## 7. `View_Management_Orders_Reviews_Settings.png` (Mục 4.1.2 — Thay `V_IntegrationSettingsPage` bằng `V_NotificationSettingsPage`, bổ sung `payment_provider` & `shipping_provider` vào `V_ShopSettingsPage`)

```plantuml
@startuml View_Management_Orders_Reviews_Settings
hide circle
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam nodesep 55
skinparam ranksep 60

abstract class V_ManagementPage #EBF2FC ##3C6EB4 {
}

class V_OrderStatusBar #EBF2FC ##3C6EB4 {
  - steps
  - current_status
  --
  + show(status)
}

class V_OrderListPage #F5EAF9 ##7B3FA0 {
  - orders
  - payments
  - filter_status
  - filter_payment_status
  - filter_date
  --
  + showOrders(orders, payments)
  + onFilter()
  + onOrderSelect(order_id)
}

class V_OrderDetailPage #F5EAF9 ##7B3FA0 {
  - order
  - items
  - payment
  - shipment
  - allowed_actions
  - reject_reason
  - status_bar
  --
  + showOrder(order, items, payment, shipment, allowed_actions)
  + onAction(action)
}

class V_ShipOrderPage #F5EAF9 ##7B3FA0 {
  - order
  - carrier
  - tracking_code
  - carrier_api_enabled
  --
  + showShipForm(order, carrier_api_enabled)
  + onConfirmShipment()
  + onCreateShipmentViaApi()
  + onCancel()
}

class V_ReviewListPage #F5EAF9 ##7B3FA0 {
  - reviews
  - selected_review
  - reply_text
  --
  + showReviews(reviews)
  + onReviewSelect(review_id)
  + showReviewDetail(review, product_name, customer_name)
  + onApprove()
  + onHide()
  + onPostReply()
}

class V_NotificationSettingsPage #F5EAF9 ##7B3FA0 {
  - provider
  - credentials
  - sender_name
  - sender_email
  --
  + showSettings(notification_settings)
  + onSave()
  + showTestEmailResult(accepted, error)
  + onCancel()
}

class V_ShopSettingsPage #F5EAF9 ##7B3FA0 {
  - shop_name
  - shop_address
  - shop_phone
  - shop_email
  - payment_provider
  - bank_transfer_enabled
  - cod_enabled
  - bank_name
  - bank_account_number
  - bank_account_holder
  - payment_time_limit_hours
  - shipping_provider
  - shipping_fee
  - low_stock_threshold
  - review_moderation
  - privacy_policy
  - return_policy
  --
  + showSettings(settings)
  + onSave()
  + onCancel()
}

class V_OwnerAccountPage #F5EAF9 ##7B3FA0 {
  - full_name
  - email
  - phone
  - current_password
  - new_password
  - confirm_new_password
  --
  + showProfile(user)
  - hasChanges()
  + onSave()
}

V_OrderListPage -up-|> V_ManagementPage
V_OrderDetailPage -up-|> V_ManagementPage
V_ShipOrderPage -up-|> V_ManagementPage
V_ReviewListPage -up-|> V_ManagementPage
V_NotificationSettingsPage -up-|> V_ManagementPage
V_ShopSettingsPage -up-|> V_ManagementPage
V_OwnerAccountPage -up-|> V_ManagementPage

V_OrderDetailPage "1" *-- "1" V_OrderStatusBar : status_bar

@enduml
```

---

## 8. `Control_Overview.png` (Mục 4.1.2 — Vẽ lại chuẩn UML Class Diagram, đủ 12 Controller + 3 Interfaces + đủ phương thức Mục 4.2.3)

```plantuml
@startuml Control_Overview
hide circle
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam nodesep 45
skinparam ranksep 55

skinparam class {
  BackgroundColor #F5EAF9
  HeaderBackgroundColor #DEC2E8
  BorderColor #7B3FA0
  BorderThickness 1.2
  FontColor #000000
}

skinparam interface {
  BackgroundColor #EBF2FC
  BorderColor #3C6EB4
  BorderThickness 1.2
}

interface PaymentProvider <<interface>> #EBF2FC
interface ShippingProvider <<interface>> #EBF2FC
interface NotificationProvider <<interface>> #EBF2FC

class C_AccountController {
  - current_session: object
  - token_expiry_minutes: int
  --
  + register(): Success / Errors
  + login(): Session / Error
  + logout(): void
  + requestPasswordReset(): Confirmation
  + validateResetToken(): boolean
  + resetPassword(): Success / Errors
  + getOwnerProfile(): M_User
  + updateOwnerProfile(): Success / Errors
  + changeOwnerPassword(): Success / Errors
}

class C_CatalogController {
  - default_page_size: int
  --
  + browseCatalog(): dict
  + searchProducts(): dict
  + getProductDetails(): dict
}

class C_CartController {
  - session_id: string
  --
  + getCart(): M_Cart
  + validateCustomization(): dict / Errors
  + addItem(): M_Cart / Notice
  + updateItemQuantity(): M_Cart / Notice
  + removeItem(): M_Cart
}

class C_ProductController {
  - allowed_image_types: list<string>
  --
  + listAllProducts(): list<M_Product>
  + getProductForEdit(): dict
  + uploadProductImage(): string / Error
  + createProduct(): Success / Errors
  + editProduct(): Success / Errors
  + toggleProductVisibility(): Success / Failure
  + deleteProduct(): Success / Failure
  + getCustomizationOptions(): dict
  + saveCustomizationOption(): Success / Errors
  + deleteCustomizationOption(): Success / Failure
}

class C_StockController {
  - shop_settings: M_ShopSettings
  --
  + getStockList(): dict
  + getStockDetails(): dict
  + adjustStock(): Success / Errors
  + getLowStockProducts(): list<M_Product>
}

class C_ReportController {
  - best_seller_limit: int
  --
  + generateSalesReport(): dict
}

class C_OrderController {
  - payment_controller: C_PaymentController
  - notification_controller: C_NotificationController
  --
  + placeOrder(): M_Order / Errors
  + trackOrder(): dict / Error
  + getOrderHistory(): list<M_Order>
  + getCustomerOrderDetails(): dict / Error
  + filterOrders(): list<M_Order>
  + getOrderDetails(): dict / Error
  + confirmOrder(): Success / Failure
  + rejectOrder(): Success / Failure
  + startPreparation(): Success / Failure
  + completeOrder(): Success / Failure
}

class C_PaymentController {
  - payment_provider: PaymentProvider
  --
  + initiatePayment(): dict
  + markAsPaid(): Success / Failure
  + cancelUnpaidOrder(): Success / Failure
}

class C_ShipmentController {
  - shipping_provider: ShippingProvider
  --
  + shipOrder(): Success / Errors
  + createShipmentViaApi(): M_Shipment / Errors
  + getShipmentByOrder(): M_Shipment
}

class C_ReviewController {
  - shop_settings: M_ShopSettings
  --
  + getReviewFormData(): dict / Error
  + submitOrEditReview(): Success / Errors
  + listReviews(): list<M_Review>
  + getReviewDetails(): dict / Error
  + moderateReview(): Success / Failure
  + replyToReview(): Success / Errors
}

class C_ShopSettingsController {
  - settings_model: M_ShopSettings
  --
  + getSettings(): M_ShopSettings
  + saveSettings(): Success / Errors
}

class C_NotificationController {
  - notification_provider: NotificationProvider
  - max_retry_attempts: int
  --
  + getNotificationSettings(): M_NotificationSettings
  + saveAndTestSettings(): Success / Error
  + sendNotification(): void
  + retryFailedNotifications(): void
}

' Collaborations between controllers
C_OrderController --> "1" C_PaymentController
C_OrderController --> "1" C_NotificationController
C_AccountController ..> C_NotificationController : <<use>>
C_PaymentController ..> C_NotificationController : <<use>>
C_ShipmentController ..> C_NotificationController : <<use>>
C_ReportController ..> C_StockController : <<use>>

' External integration interfaces
C_PaymentController --> "1" PaymentProvider
C_ShipmentController --> "1" ShippingProvider
C_NotificationController --> "1" NotificationProvider

' Layout hints (keep diagram compact for landscape page)
C_CatalogController -[hidden]right- C_CartController
C_CartController -[hidden]right- C_ProductController
C_ProductController -[hidden]right- C_ReviewController
C_ReportController -[hidden]down- C_StockController
C_ShopSettingsController -[hidden]down- C_CatalogController

@enduml
```

---

## 9. `4.4.3 Customer Screen Flow.png` (Mục 4.4.3 — Bỏ mũi tên sai từ `C8 Track Order` sang `C13 Write Review`)

```plantuml
@startuml Customer_Screen_Flow
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam nodesep 45
skinparam ranksep 50

skinparam rectangle {
  BackgroundColor #FFFFFF
  BorderColor #000000
  BorderThickness 1.5
  RoundCorner 0
}

skinparam arrow {
  Color #000000
  Thickness 1.3
}

rectangle "<color:#666666>C1, C2</color>\n**Homepage (Catalog)**" as Home
rectangle "<color:#666666>C3, C4</color>\n**Product Details**" as Detail
rectangle "<color:#666666>C5</color>\n**Shopping Cart**" as Cart
rectangle "<color:#666666>C6</color>\n**Check Out**" as Checkout
rectangle "<color:#666666>C7</color>\n**Order Placed /**\n**Payment**" as Placed
rectangle "<color:#666666>C8</color>\n**Track Order**" as Track

rectangle "<color:#666666>C10</color>\n**Log In**" as Login
rectangle "<color:#666666>C12</color>\n**My Orders**" as MyOrders
rectangle "<color:#666666>C13</color>\n**Write Review**" as Review

rectangle "<color:#666666>C9</color>\n**Register**" as Register
rectangle "<color:#666666>C11</color>\n**Reset Password**" as Reset

' Guest & common purchase path
Home -right-> Detail
Detail -right-> Cart
Cart -right-> Checkout
Checkout -down-> Placed
Placed -left-> Track

' Auth & member path (C13 ONLY reachable from C12 My Orders)
Home -down-> Login : Log In
Login -down-> Register : Register
Register -up-> Login
Login -down-> Reset : Forgot password
Login -right-> MyOrders
MyOrders -right-> Review : completed order

caption \n<color:#666666>Track Order and Cart are reachable from the header of every customer page.</color>

@enduml
```

---

## 10. `4.4.3 Shop Owner and Administrator Screen Flow.png` (Mục 4.4.3 — Sửa `A1 Shop Settings`, `A2 Notification Settings` và chú thích route đăng nhập admin riêng)

```plantuml
@startuml Management_Screen_Flow
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam nodesep 25
skinparam ranksep 45

skinparam rectangle {
  BackgroundColor #FFFFFF
  BorderColor #000000
  BorderThickness 1.5
  RoundCorner 0
}

skinparam arrow {
  Color #000000
  Thickness 1.3
}

rectangle "<color:#666666>C10</color>\n**Admin Log In**" as AdminLogin
rectangle "<color:#666666>O11</color>\n**Dashboard**" as Dashboard
rectangle " **Sidebar navigation - available on every management screen** " as Sidebar #F2F2F2

rectangle "<color:#666666>O1</color>\n**Products**" as Products
rectangle "<color:#666666>O3</color>\n**Stock**" as Stock
rectangle "<color:#666666>O4</color>\n**Orders**" as Orders
rectangle "<color:#666666>O10</color>\n**Reviews**" as Reviews
rectangle "<color:#666666>A2</color>\n**Notification**\n**Settings**" as NotifSettings
rectangle "<color:#666666>A1</color>\n**Shop**\n**Settings**" as ShopSettings
rectangle "<color:#666666>A3</color>\n**Owner**\n**Account**" as OwnerAccount

rectangle "<color:#666666>O1</color>\n**Product Form**" as ProductForm
rectangle "<color:#666666>O2</color>\n**Customization**\n**Options**" as Options

rectangle "<color:#666666>O5 - O9</color>\n**Order Details**" as OrderDetails
rectangle "<color:#666666>O8</color>\n**Ship Order**" as ShipOrder

AdminLogin -right-> Dashboard
Dashboard -down-> Sidebar

Sidebar -down-> Products
Sidebar -down-> Stock
Sidebar -down-> Orders
Sidebar -down-> Reviews
Sidebar -down-> NotifSettings
Sidebar -down-> ShopSettings
Sidebar -down-> OwnerAccount

Products -down-> ProductForm
ProductForm -down-> Options

Orders -down-> OrderDetails
OrderDetails -down-> ShipOrder

caption \n<color:#666666>Shop Owner and Administrator authenticate through the separate secure admin login route (C10).</color>

@enduml
```
