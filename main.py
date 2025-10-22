import pandas as pd
import numpy as np
from scipy import stats as scipy_stats

df = pd.read_excel('students_performance.xlsx')
print(pd.DataFrame(df))

# 1. head(5), tail(5) və sample(3) ilə datasetə bax.
# Sual: Tələbələrin hansı qeydləri maraqlı görünür (çox yüksək / çox aşağı GPA və ya fərqli department)?

print('1. Task\n',df.head(5))
print(df.tail(5))
print(df.sample(3))

# 2. info() nəticəsinə bax və hansı sütunlarda boş dəyər varsa qeyd et.
#  Hər sütunun dtype-ını yaz.
#  Sual: hansı sütunlar ədədi, hansılar kateqorikdir?

print(df.info())
null_columns = df.columns[df.isna().any()]
print(df[null_columns].isna().sum())
nan_rows = df[df.isna().any(axis=1)]
print(nan_rows)
for index, row in df[df.isna().any(axis=1)].iterrows():
    nan_cols = row[row.isna()].index.tolist()
    print(f"Row {index} → NaN in columns: {nan_cols}")
print(df.dtypes)

# 3. describe() nəticəsinə bax, GPA və MathScore üçün mean, median, std müqayisə et.
#  Yekun: GPA paylanması simmetrikdirmi?

describe_of_dataframe = df.describe()

numeric_cols = df.select_dtypes(include='number').columns
describe_of_dataframe.loc['median'] = df[numeric_cols].median()

print(describe_of_dataframe.loc[['mean','median','std'], ['GPA','MathScore']])
#Mean (3.008) ≈ Median (3.000) Simmetrik ola biler

#4. Əgər HasScholarship və AttendanceRate sütunları “object” kimi oxunubsa,
 # onları uyğun tiplərə çevir (bool, float).
 # Sual: Niyə tip uyğunluğu statistik analizdə vacibdir?

df['HasScholarship'].astype(bool)
df['AttendanceRate'].astype(float)

#inplace
# df['HasScholarship'] = df['HasScholarship'].astype(bool)
# df['AttendanceRate'] = df['AttendanceRate'].astype(float)

# 5. isnull().sum() ilə yoxla.
#  Boş dəyərlər varsa — GPA üçün median, Department üçün ən çox rast gəlinəni ilə doldur.
#  Sual: niyə median mean-dən daha sabit seçimdir?

count_of_isnull = df.isnull().sum()
count_of_isnan = df.isna().sum()
print('___',df[df.isna().any(axis=1)])
df['GPA'].fillna(df['GPA'].median(), inplace=True)
df['Department'].fillna(df['Department'].mode().iloc[0], inplace=True)
# df.to_excel('students_performance.xlsx')
print('Null Count....',count_of_isnull,'\n',count_of_isnan)
print(df.mode())
#median-sort edir azdan coxa ve ortakaini goturur tek dise len cutduse outadaki 2 ninn oratasini goturur
#mean ise ededi ortadi sum(num)/len(sum) yeni her bir deyeri nezere alir outlier ida ona gorede median sabitdir

# 6.Department.value_counts() çıxar.
#  Sual: hansı fakültə daha çox tələbəyə malikdir və bu balanssızlıq nəyə səbəb ola bilər?

top_department = df['Department'].value_counts()
print(top_department)
print('En chox telebe olan department:\n',top_department.head(1))

#7. MathScore üçün mean və median müqayisə et.
 # Sual: fərq varsa, outlier təsirindən qaynaqlanırmı?

mean_math_score = df['MathScore'].mean()
median_math_score = df['MathScore'].median()
print(mean_math_score)
print(median_math_score)

Q1 = df['MathScore'].quantile(0.25)
Q3 = df['MathScore'].quantile(0.75)
IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR

outliers = df[(df['MathScore'] < lower) | (df['MathScore'] > upper)]
print("Outlier Count:", outliers.shape[0])
print(outliers[['MathScore']])
# 8. # Təqaüd alan və almayan tələbələrin orta GPA-sını müqayisə et.
#  Sual: Təqaüdün tədris nəticəsinə real təsiri varmı?

avg_gpa_by_scholarship = df.groupby('HasScholarship')['GPA'].mean()
print(avg_gpa_by_scholarship)

# 9. GPA, MathScore, ReadingScore, WritingScore, AttendanceRate arasında korelyasiya matrisini çıxar.
#  Sual: hansılar bir-biri ilə daha güclü əlaqədədir?
cols = ['GPA', 'MathScore', 'ReadingScore', 'WritingScore', 'AttendanceRate']
corr_matrix = df[cols].corr()
print(corr_matrix)

# 10. MathScore üçün Q1, Q3, IQR hesabla.
#  Ən aşağı və ən yüksək outlier-ləri tap.
#  Sual: bu dəyərlər hansı tələbələrdədir və niyə fərqlənirlər?
q1 = df['MathScore'].quantile(0.25)
q3 = df['MathScore'].quantile(0.75)

IQR = q3 - q1
lower = q1 - 1.5 * IQR
upper = q3 + 1.5 * IQR
outliers=df[(df['MathScore'] < lower) | (df['MathScore'] > upper)]
print(outliers[['MathScore']])

#11. MathScore və GPA üçün z-score hesabla.
 # |z| > 3 dəyərləri tap.
 # Sual: IQR və Z-score fərqli nəticə verir? Niyə?


df['MathScore_Z'] = (df['MathScore'] - df['MathScore'].mean()) / df['MathScore'].std()
df['GPA_Z'] = (df['GPA'] - df['GPA'].mean()) / df['GPA'].std()

math_outliers = df[df['MathScore_Z'].abs() > 3]
gpa_outliers = df[df['GPA_Z'].abs() > 3]

print("MathScore Outliers:\n", math_outliers[['MathScore', 'MathScore_Z']])
print("GPA Outliers:\n", gpa_outliers[['GPA', 'GPA_Z']])

#12. groupby("Department")["GPA"].agg(["mean","median","count"]) çıxar.
 # Sual: Hər fakültənin GPA səviyyəsi bir-birindən fərqlidirmi?

print(df.groupby('Department')['GPA'].agg(['mean','median','count']))
# umumi olaraq departmentler arasinda GPA seviyyesinde mueyyen kicik ferqler var.

# 13. Gender üzrə GPA və MathScore medianlarını müqayisə et.
#  Sual: fərq böyükdürmü? Əgər varsa, səbəb nə ola bilər?

print(df.groupby('Gender')['GPA'].median())
print(df.groupby('Gender')['MathScore'].median())
#ferq cox deyil

# 14. ●	Histogram: GPA və MathScore üçün paylanma
#
# ●	Boxplot: fakültələr üzrə GPA
#
# ●	Scatterplot: AttendanceRate vs GPA (rəngləndirmə HasScholarship-a görə)
#  Sual: hansı vizualizasiyadan ən çox nəticə çıxarmaq olur?

import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(12,5))

plt.subplot(1, 2, 1)
sns.histplot(df['GPA'], bins=15, kde=True, color='skyblue')
plt.title('GPA Distribution')

plt.subplot(1, 2, 2)
sns.histplot(df['MathScore'], bins=15, kde=True, color='salmon')
plt.title('MathScore')

plt.tight_layout()
plt.show()

plt.figure(figsize=(8,6))
sns.boxplot(x='Department', y='GPA', data=df, palette='Set2')
plt.title('department GPA Distribution')
plt.xticks(rotation=45)
plt.show()

plt.figure(figsize=(8,6))
sns.scatterplot(data=df, x='AttendanceRate', y='GPA', hue='HasScholarship', palette='coolwarm')
plt.title('AttendanceRate vs GPA  ')
plt.show()

# 15. Aşağıdakıları yaz:
# ●	Dataset ölçüsü və struktur xülasəsi
# ●	Əsas statistik müşahidələr (mean, median, std)
# ●	Outlier-lər və onların təsiri
# ●	Korelyasiya və paylanma nəticəsi
# ●	“Nəticə”: hansı amillər tələbənin performansını ən çox təsir edir?
print(f"- The dataset contains {df.shape[0]} students and {df.shape[1]} columns.")
print(f"- Columns: {list(df.columns)}")
print(f"- Missing values per column:\n{df.isnull().sum()}\n")
print("Key Statistical Observations (mean, median, std):")
stats = df[['GPA', 'MathScore', 'AttendanceRate']].agg(['mean', 'median', 'std'])
print(stats, "\n")
z_scores = scipy_stats.zscore(df[['GPA', 'MathScore']].dropna())
outliers_count = (abs(z_scores) > 3).sum(axis=0)
print(f"- Number of outliers in GPA: {outliers_count[0]}")
print(f"- Number of outliers in MathScore: {outliers_count[1]}")
corr = df[['GPA', 'MathScore', 'ReadingScore', 'WritingScore', 'AttendanceRate']].corr()
print(corr, "\n")