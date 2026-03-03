# Life & Finance Manager (Django Templates + Enhanced Admin) — خطة المشروع
> **تقسيم الوثيقة إلى 4 أجزاء**  
> هذا الملف = **Part 3/4**  
> (تصميم الواجهات Templates UX + Dashboard Widgets + Admin Strategy + الرسومات)

---

## Part 3/4 — تصميم الواجهات ولوحة التحكم (UX + Admin)

---

## 1) فلسفة الواجهات (UX Philosophy)

### 1.1 فصل واضح بين:
- **الإدارة (Admin)**  
  لإدخال البيانات، التعديل، الإجراءات الثقيلة.
- **المتابعة (Templates Dashboard)**  
  للقراءة السريعة واتخاذ القرار.

> Admin = التحكم  
> Templates = الرؤية

---

## 2) صفحات Django Templates (User-facing)

### 2.1 الصفحات الأساسية
- Dashboard الرئيسية
- Clients (قائمة + تفاصيل)
- Home Finance (دخل / مصروف)
- Assets (قائمة + تفاصيل)
- Reports (تقارير)

> لا يوجد CRUD ثقيل في Templates  
> أي تعديل حقيقي يتم من Admin

---

## 3) Dashboard الرئيسية (Templates)

### 3.1 Widgets أساسية
- **Total Income (This Month)**
- **Total Expenses (This Month)**
- **Net Result**
- **Overdue Invoices Count**
- **Upcoming Invoices (List)**

### 3.2 الهدف من الصفحة
- تشوف وضعك المالي في أقل من 30 ثانية
- تعرف:
  - هل في فلوس متأخرة؟
  - الشهر ده داخل ولا خارج؟
  - إيه اللي جاي قريب؟

### 3.3 Dashboard Layout (Conceptual)
```mermaid
flowchart TB
  DASH[Dashboard Page]

  DASH --> W1[Income This Month]
  DASH --> W2[Expenses This Month]
  DASH --> W3[Net Result]

  DASH --> W4[Overdue Count]
  DASH --> W5[Upcoming Invoices List]
```

---

## 4) Clients Pages (Templates)

### 4.1 Clients List
يعرض:
- اسم العميل
- إجمالي المدفوع
- عدد المتأخرات
- Next Due Date

### 4.2 Client Details
يعرض:
- بيانات العميل
- الخطط المرتبطة به
- الاستحقاقات (Invoices)
- الحركات المالية (Transactions)

```mermaid
flowchart LR
  CL[Clients List] --> CD[Client Details]
  CD --> CP[Plans]
  CD --> CI[Invoices]
  CD --> CT[Transactions]
```

---

## 5) Home Finance Pages

### 5.1 Personal Income
- دخل غير مرتبط بعميل
- مكافآت / دخل جانبي

### 5.2 Personal Expenses
- مصروفات متكررة
- مصروفات مرة واحدة

### 5.3 الهدف
- تفصل فلوس حياتك عن فلوس الشغل
- تشوف مصاريفك بوضوح

```mermaid
flowchart TB
  HF[Home Finance]
  HF --> HFI[Income]
  HF --> HFE[Expenses]
```

---

## 6) Assets Pages

### 6.1 Assets List
- اسم الأصل
- نوعه
- صافي الدخل الشهري

### 6.2 Asset Details
- الخطط المرتبطة بالأصل
- دخل الإيجار
- مصروفات الصيانة
- Net per asset

```mermaid
flowchart LR
  ASL[Assets List] --> ASD[Asset Details]
  ASD --> ASP[Plans]
  ASD --> ASI[Income Transactions]
  ASD --> ASE[Expense Transactions]
```

---

## 7) Reports Pages (Templates)

### 7.1 Cashflow Report
- Monthly
- Yearly

### 7.2 Overdue Report
- حسب العميل
- حسب الفترة

### 7.3 الهدف
- قرارات مالية
- مراجعة تاريخية

```mermaid
flowchart TB
  RPT[Reports]
  RPT --> CF[Cashflow]
  RPT --> OVD[Overdue]
```

---

## 8) Django Admin Strategy (الجزء الأهم)

### 8.1 Admin هو قلب النظام
كل CRUD يتم هنا:
- Parties
- Assets
- Categories
- Recurring Plans
- Invoices
- Transactions

### 8.2 Admin Actions
- Mark invoices as paid
- Mark invoices as skipped
- Bulk update statuses

### 8.3 Admin Filters
- By date
- By status
- By category
- By direction

### 8.4 Admin Dashboard Widgets
(باستخدام Enhanced Admin Theme)
- Overdue invoices count
- Upcoming invoices today / this week
- This month income / expense
- Active plans count

```mermaid
flowchart TB
  ADM[Admin Dashboard]
  ADM --> AW1[Overdue Invoices]
  ADM --> AW2[Upcoming Invoices]
  ADM --> AW3[Monthly Income]
  ADM --> AW4[Monthly Expense]
  ADM --> AW5[Active Plans]
```

---

## 9) Admin vs Templates — Responsibility Split
```mermaid
flowchart LR
  ADMIN[Django Admin]
  TEMPLATES[Django Templates]

  ADMIN --> CRUD[Create / Update / Delete]
  ADMIN --> ACTIONS[Bulk Actions]
  ADMIN --> VALIDATION[Business Validation]

  TEMPLATES --> READ[Read Only Views]
  TEMPLATES --> SUMMARY[Summaries]
  TEMPLATES --> REPORTS[Reports]
```

---

## 10) UX Rules مهمة
- لا زرار “Delete” للفلوس
- أي تعديل مالي = Transaction جديدة
- كل رقم في Dashboard قابل للتتبع
- لا يوجد “رقم سحري” بدون مصدر

---

## What’s next — Part 4/4
الجزء الرابع والأخير هيغطي:
- خطة التنفيذ خطوة بخطوة
- ترتيب التطوير (Roadmap)
- مخاطر محتملة وحلولها
- إمكانيات التوسّع المستقبلية

اكتب:  
هات Part 4
