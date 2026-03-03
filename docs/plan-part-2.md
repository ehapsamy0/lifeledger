# Life & Finance Manager (Django Templates + Enhanced Admin) — خطة المشروع
> **تقسيم الوثيقة إلى 4 أجزاء**  
> هذا الملف = **Part 2/4**  
> (تصميم الداتا + القواعد المنطقية + تدفق النظام الداخلي + رسومات Mermaid)

---

## Part 2/4 — تصميم النظام الداخلي (Data + Logic + Flow)

---

## 1) فلسفة التصميم (Design Philosophy)

النظام مبني على مبدأين أساسيين:

### 1.1 افصل بين:
- **ما هو متوقع أن يحدث** (Plans / Invoices)
- **ما حدث فعليًا** (Transactions)

وده يمنع:
- خلط الحسابات
- فقدان تاريخ التحصيل
- صعوبة معرفة المتأخرات

### 1.2 كل شيء يُدار من Admin
- Django Admin = لوحة التحكم الأساسية
- Templates = Dashboard وقراءة سريعة فقط
- لا توجد عمليات مالية “سحرية” بدون تسجيل واضح

---

## 2) الكيانات الأساسية (Data Model Conceptual)

### 2.1 Party (الطرف)
يمثل أي جهة مرتبطة بالمال:

| النوع | مثال |
|-----|------|
| Client | عميل بيدفع لك |
| Tenant | مستأجر |
| Vendor | جهة بتدفع لها |
| Other | أي حالة خاصة |

> Party اختياري في بعض الحالات (مصروف بيت بدون طرف).

---

### 2.2 Asset (الأصل)
يمثل أي أصل ليه دخل أو مصروف:

- شقة إيجار
- محل
- مشروع جانبي
- عربية (لو حابب تحسب مصاريفها)

> الأصل **لا يتحرك ماليًا لوحده**  
> كل الحركة بتيجي من Plan أو Transaction.

---

### 2.3 Category (التصنيف)
تصنيف محاسبي مبسّط:

- scope:
  - business
  - personal
  - asset
- direction:
  - income
  - expense

أمثلة:
- Business / Income → Client Payments
- Personal / Expense → Home Internet
- Asset / Income → Apartment Rent
- Asset / Expense → Maintenance

---

## 3) Recurring Plan (الخطة المتكررة)

### 3.1 لماذا Recurring Plan؟
لأن:
- أغلب الفلوس في حياتك **متكررة**
- العميل مش محتاج تضيفه كل مرة
- المصاريف ثابتة غالبًا

### 3.2 مكونات الخطة
- amount
- currency
- direction (income / expense)
- frequency (monthly / 6 months / yearly)
- interval (لو custom)
- next_due_date
- is_active

### 3.3 أمثلة خطط
- Client A → 10,000 EGP / monthly
- Client B → 60,000 EGP / every 6 months
- Home Rent → 5,000 EGP / monthly
- Apartment Maintenance → 3,000 EGP / every 6 months

---

## 4) Invoice (الاستحقاق)

### 4.1 ما هو Invoice؟
هو:
> “مبلغ **مفروض** يتحصل أو يتدفع في تاريخ معين”

### 4.2 خصائص الاستحقاق
- مرتبط بخطة واحدة
- له due_date
- له status
- لا يُنشئ حركة مالية تلقائيًا

### 4.3 حالات الاستحقاق
- due → مستحق
- late → متأخر
- paid → مدفوع
- skipped → تم تجاهله
- cancelled → أُلغي

---

## 5) Transaction (الحركة المالية)

### 5.1 ما هي Transaction؟
هي:
> “حدث مالي فعلي حصل”

### 5.2 خصائص الحركة
- تاريخ فعلي
- مبلغ
- اتجاه (دخل / مصروف)
- طريقة دفع (كاش / تحويل / غيره)
- ممكن تكون مرتبطة بـ Invoice أو لا

### 5.3 أمثلة
- استلمت من عميل متأخر → Transaction مرتبطة بـ Invoice متأخرة
- اشتريت حاجة كاش → Transaction بدون Invoice
- مصروف طارئ → Transaction مباشرة

---

## 6) القواعد المنطقية (Business Rules)

### 6.1 توليد الاستحقاقات
- كل Plan نشطة
- لو `next_due_date <= today`
  - يولَّد Invoice
  - يتم تحديث next_due_date للدورة التالية

### 6.2 التأخير
- لو Invoice:
  - status = due
  - due_date < today
→ تتحول إلى late

### 6.3 الدفع
- عند Mark as Paid:
  - إنشاء Transaction
  - ربطها بالـ Invoice
  - تحديث status = paid
  - تسجيل paid_at

### 6.4 لا يوجد حذف مالي
- لا يتم حذف Transactions
- في الغلط: اعمل Transaction عكسية (refund / adjustment)

---

## 7) التدفق الداخلي للنظام (Internal Flow)

### 7.1 توليد الاستحقاقات (Scheduled)
```mermaid
sequenceDiagram
  autonumber
  participant JOB as Scheduler
  participant PLAN as Recurring Plan
  participant INV as Invoice

  JOB->>PLAN: Check active plans
  PLAN->>INV: Create invoice if due
  PLAN->>PLAN: Advance next_due_date
```

### 7.2 التحصيل أو الدفع
```mermaid
sequenceDiagram
  autonumber
  participant USER as You
  participant INV as Invoice
  participant TX as Transaction

  USER->>INV: Mark as Paid
  INV->>TX: Create transaction
  INV->>INV: status = paid
```

### 7.3 مصروف مباشر (بدون خطة)
```mermaid
sequenceDiagram
  autonumber
  participant USER as You
  participant TX as Transaction

  USER->>TX: Create expense transaction
```

---

## 8) العلاقة بين الـ Admin والـ Templates

### 8.1 Admin Dashboard
يُستخدم لـ:
- إدارة كل البيانات
- CRUD كامل
- Bulk actions
- Filters
- Widgets (Overdue / Totals)

### 8.2 Templates Dashboard
يُستخدم لـ:
- قراءة سريعة
- نظرة شهرية
- تقارير مختصرة
- بدون CRUD ثقيل

```mermaid
flowchart LR
  ADMIN[Django Admin] --> DATA[(Data)]
  DATA --> DASH[Templates Dashboard]
```

---

## 9) أخطاء شائعة التصميم يتجنبها النظام
❌ تسجيل الدخل بدون معرفة هل هو متأخر

❌ نسيان مصروفات متكررة

❌ خلط فلوس البيت مع الشغل

❌ عدم القدرة على معرفة “ليه الرقم ده طلع كده؟”

---

## 10) ماذا يضمن هذا التصميم؟
مرونة عالية

قابلية توسع لاحق

وضوح كامل للتاريخ المالي

سهولة تطوير Features إضافية بدون كسر النظام

---

## What’s next — Part 3/4
الجزء الثالث هيغطي:
- تصميم الصفحات (Templates UX)
- Dashboard Widgets بالتفصيل
- Admin customization strategy
- أمثلة شاشات (conceptual, مش UI)

اكتب:  
هات Part 3
