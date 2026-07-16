import pandas as pd
import numpy as np
from scipy import stats
from scipy.stats import mannwhitneyu
import statsmodels.api as sm
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

# --- Import Data ---#
df = pd.read_csv("cloud_latency_large.csv")

# --- Data Cleaning & Organization ---#
df.isnull().sum()
df.duplicated().sum()

false_counts =  (df["latency_ms"] <= 0).sum()

Q1 = df['latency_ms'].quantile(0.25)
Q3 = df['latency_ms'].quantile(0.75)
IQR = Q3 - Q1
Lower_bound = Q1 - 1.5 * IQR
Upper_bound = Q3 + 1.5 * IQR
Outliers_count = ((df['latency_ms'] < Lower_bound) | (df['latency_ms'] > Upper_bound)).sum()
P99 = df['latency_ms'].quantile(0.99)
df['latency_ms'] = df['latency_ms'].clip(upper=P99)

df['timestamp'] = pd.to_datetime(df['timestamp'])

df["latency_ms_bin"] = np.where(df["latency_ms"] > 150, 1, 0)

# --- Data Analysis (EDA) ---#
# Descriptive Analysis
df.head()
df.shape
df.describe()

plt.hist(df['latency_ms'])
plt.xlabel('Latency (ms)')
plt.ylabel('Count')

# Inferential Analysis
# Probability Distribution
df['latency_ms_bin'].value_counts().plot(kind='bar', color=['skyblue', 'salmon'])
plt.title('Total Calls (0=Loaded on Time, 1=Failed to Load)')
plt.xticks(rotation=0)

# Simple Probability
A = df['latency_ms_bin'].value_counts().get(0,0)
B = df['latency_ms_bin'].value_counts().get(1,0)
Total = df['latency_ms_bin'].count()
P_A = A/Total * 100
P_B = B/Total * 100
print(f"Probability of a Request to Fail Loading: {P_B}")

# Conditional Probability
Slow_requests = (df["latency_ms"] > 200).value_counts().get(True,0)
C = ((df["latency_ms"] > 200) & (df["status"] != 200)).sum()
P_C = C/Slow_requests * 100
print(f"Probability of a Request & Status Fail Loading : {P_C}")

# Hypothesis Testing
# H0: There is no difference between Old and New Network (Config X = Config Y)
# H1: The New Network is Better (Config Y > Config X)
Group_X = df["config"] == 'X'
join_X = df.loc[Group_X, "latency_ms"]
Group_Y = df["config"] == 'Y'
join_Y = df.loc[Group_Y, "latency_ms"]
join_XY = np.array(join_Y, join_X)
nobs = np.array([len(join_Y), len(join_X)])
stat, p_value = mannwhitneyu(join_Y, join_X, alternative='less')
if p_value < 0.05:
    # Reject H0
    print("The New Network is Better Than the Old")
elif p_value >= 0.05:
    # Fail to Reject H0
    print("There is No Difference Between Old and New Network")
# Confidence Intervals
margin_error_X = 1.96 * join_X.std() / np.sqrt(len(join_X))
margin_error_Y = 1.96 * join_Y.std() / np.sqrt(len(join_Y))
Lower_bound_X = join_X.mean() - margin_error_X
Upper_bound_X = join_X.mean() + margin_error_X
Confidence_interval_X = f"[{Lower_bound_X}, {Upper_bound_X}]"
print(f"95% Confidence Interval For Old Network: {Confidence_interval_X}")
Lower_bound_Y = join_Y.mean() - margin_error_Y
Upper_bound_Y = join_Y.mean() + margin_error_Y
Confidence_interval_Y = f"[{Lower_bound_Y}, {Upper_bound_Y}]"
print(f"95% Confidence Interval For New Network: {Confidence_interval_Y}")

# Correlations & Regression Model
df['config_to_num'] = np.where(df['config'] == 'Y', 1, 0)
R = df[["config_to_num", "latency_ms", "payload_size_kb", "status"]].corr()
A = df["config_to_num"].to_numpy().reshape(-1, 1)
B = df["latency_ms"].to_numpy().reshape(-1, 1)
model = LinearRegression()
model.fit(A, B)
R2 = model.score(A, B)
B_pred = model.predict(A)
MAE = mean_absolute_error(B, B_pred)

plt.figure(figsize=(10, 6))
A_jitter = A + np.random.uniform(-0.1, 0.1, size=A.shape)
plt.scatter(A_jitter, B, alpha=0.05, color='royalblue', label='Data (with Jitter)')
plt.xlabel('config')
plt.ylabel('latency_ms')
plt.title('Linear Regression: Network VS Request Speed')

# Business Analysis - ROI
filtered_X = ((df["config"] == "X") & (df["latency_ms_bin"] == 1)).sum()
filtered_Y = ((df["config"] == "Y") & (df["latency_ms_bin"] == 1)).sum()
filtered_Total = (df["latency_ms_bin"] == 1).sum()
Cost_Total = filtered_Total * 0.01
Cost_X = filtered_X * 0.01
Cost_Y = filtered_Y * 0.01
Saving_Cost = Cost_X - Cost_Y
ROI =  (Saving_Cost / Cost_X) * 100
print(f"Saved Cost With New Network: {Saving_Cost}")
print(f"Cost Reduction Improvement: {ROI}")
a