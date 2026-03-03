# Life & Finance Manager (Django Templates + Enhanced Admin) — خطة المشروع
> **تقسيم الوثيقة إلى 4 أجزاء**.  
> هذا الملف = **Part 1/4** (التعريف + الأهداف + نطاق الـ MVP + الرسومات الأساسية).

---

## Part 1/4 — الرؤية ونطاق النظام (MVP + الأساسيات)

### 1) المشكلة اللي بنحلّها
أنت محتاج نظام واحد يدير “حياتك المالية” بشكل عملي، مش محاسبة معقدة:
- **عملاء** بيدفعوا لك **شهريًا** أو **كل 6 شهور** (أو أي دورة).
- تسجيل **التحصيل الفعلي** (استلمت إمتى؟ كام؟ طريقة الدفع؟).
- إدارة **مصاريف البيت** (متكررة وغير متكررة).
- إدارة **دخل/مصاريف الأصول** (إيجارات/صيانة…).
- Dashboard بسيط يوضح: **داخل/خارج/صافي/متأخرات/قادم**.

---

### 2) الهدف من الـ MVP
نسخة أولى قوية تديك:
1) تعرف **مين عليه فلوس ومين دفع**
2) تسجل **كل حركة فلوس** (دخل/مصروف)
3) Dashboard شهري
4) تقارير أساسية (Cashflow + متأخرات + القادم)

> التركيز: “إدارة الاستحقاقات + الواقع”  
> الاستحقاق = المفروض يتحصل  
> الحركة = اللي حصل فعلًا

---

### 3) المفاهيم الأساسية (Core Concepts)
- **Party (طرف)**: عميل/مستأجر/جهة بتدفع لها (Vendor).
- **Recurring Plan (خطة متكررة)**: قاعدة تولد استحقاقات تلقائيًا (شهري/كل 6 شهور…).
- **Invoice / Due (استحقاق)**: شيء “مستحق” بتاريخ محدد.
- **Transaction (حركة مالية)**: عملية فعلية (دخل/مصروف) بتاريخ ومبلغ وطريقة دفع.
- **Category (تصنيف)**: (دخل عمل / مصروف بيت / دخل إيجار / مصروف صيانة…).
- **Asset (أصل)**: شقة/محل/أي أصل ينتج دخل أو عليه مصروفات.

---

## 4) نطاق الـ MVP (Features List)

### 4.1 إدارة العملاء والتحصيل
- CRUD العملاء (من الـ Admin)
- إنشاء **خطة دفع** لكل عميل:
  - amount, currency
  - frequency: monthly / 6 months
  - next_due_date
- توليد الاستحقاقات تلقائيًا
- تسجيل تحصيل الفاتورة (Paid) + إنشاء Transaction مرتبطة بها
- قائمة بالمتأخرات + القادم

### 4.2 إدارة مصاريف البيت
- إضافة مصروفات متكررة (الكهرباء/النت/الإيجار…)
- إضافة مصروفات مرة واحدة
- تصنيفات واضحة (Category)

### 4.3 إدارة الأصول
- CRUD للأصول (شقة إيجار…)
- دخل إيجار متكرر كخطة
- مصروفات صيانة/ضرائب (متكرر أو مرة واحدة)
- ربط الحركات بالأصل (Asset)

### 4.4 Dashboard وتقارير بسيطة
- Dashboard شهري:
  - Income, Expense, Net
  - Overdue count
  - Upcoming list
- تقرير Cashflow شهري/سنوي (أساسي)

---

## 5) الحدود (Out of Scope) في الـ MVP
(هنحطها بعدين لو احتجتها)
- Multi-user permissions متقدمة (غير مستخدم واحد/admin)
- مصروفات تفصيلية مع ميزانية Budgeting
- تصدير Excel/PDF (ممكن later)
- تكاملات دفع/إشعارات واتساب/Email (later)
- Multi-currency مع تحويل عملات (later)

---

## 6) كيف ستستخدم النظام؟ (User Journeys)

### Journey A: عميل بيدفع شهريًا
1) تضيف العميل  
2) تعمل خطة: 10,000 شهريًا تبدأ من تاريخ X  
3) النظام يولّد “استحقاق” كل شهر  
4) عند التحصيل تضغط Paid → تتسجل حركة دخل

### Journey B: مصروف بيت متكرر
1) تعمل خطة “Internet 500 EGP شهريًا”  
2) النظام يولّد الاستحقاق تلقائيًا  
3) عند الدفع تسجل حركة مصروف وتتحول Paid

### Journey C: أصل (شقة إيجار)
1) تضيف الأصل (Apartment A)  
2) خطة دخل إيجار شهري  
3) خطة مصروف صيانة كل 6 شهور (لو حابب)  
4) Dashboard يطلع صافي الأصل

---

# الرسومات (Mermaid)
> ملاحظة مهمة: موقع https://markdownlivepreview.com/ أحيانًا لا يشغّل Mermaid.  
> لو الرسومات لا تعمل عندك هناك، جرّب: https://mermaid.live/ أو GitHub / GitLab Markdown.

---

## 7) System Context (شكل النظام عامّة)
```mermaid
flowchart LR
  U[You] -->|Browser| WEB[Django Web App]
  WEB --> ADM[Django Admin Dashboard]
  WEB --> UI[Django Templates Pages]
  WEB --> DB[(Database)]
  WEB --> JOBS[Scheduled Jobs]
  JOBS --> DB
```

## 8) Core Modules (تقسيم الموديولات)
```mermaid
flowchart TB
  CORE[Core: Parties] --> BILLING[Billing: Plans & Invoices]
  ASSETS[Assets: Assets Management] --> BILLING
  BILLING --> FINANCE[Finance: Transactions & Categories]
  BILLING --> REPORTS[Reports & Dashboard]
  FINANCE --> REPORTS
```

## 9) Domain Relationships (علاقات الداتا بشكل مبسط)
```mermaid
flowchart LR
  PARTY[Party] --> PLAN[Recurring Plan]
  ASSET[Asset] --> PLAN
  PLAN --> INV[Invoice / Due]
  INV --> TX[Transaction]
  CAT[Category] --> PLAN
  CAT[Category] --> TX
```

## 10) Invoice Lifecycle (حالة الاستحقاق)
```mermaid
stateDiagram-v2
  [*] --> due
  due --> paid: record payment
  due --> late: due date passed
  late --> paid: record late payment
  due --> skipped: skip
  late --> skipped: skip
  due --> cancelled: cancel
  late --> cancelled: cancel
  paid --> [*]
  skipped --> [*]
  cancelled --> [*]
```

## 11) Generated vs Actual (الفكرة الأهم)
```mermaid
sequenceDiagram
  autonumber
  participant YOU as You
  participant PLAN as Recurring Plan
  participant INV as Invoice
  participant TX as Transaction

  YOU->>PLAN: Create plan (monthly / 6 months)
  PLAN->>INV: Generate invoice (due)
  YOU->>INV: Mark as paid
  INV->>TX: Create linked transaction
```
