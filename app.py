
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Student Performance Analysis",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Student Performance Analysis")
st.write("Analyze student marks and discover academic performance insights.")

# Sample student dataset
sample_data = {
    "Student Name": [
        "Aarav", "Diya", "Rahul", "Priya", "Arjun",
        "Meera", "Kavin", "Ananya", "Vikram", "Sneha"
    ],
    "Maths": [92, 85, 45, 78, 67, 95, 56, 88, 39, 81],
    "Science": [88, 90, 52, 75, 70, 92, 61, 84, 42, 86],
    "English": [85, 82, 60, 80, 72, 89, 65, 91, 48, 79],
    "Computer": [95, 93, 48, 88, 75, 98, 70, 96, 45, 90],
    "Attendance": [95, 92, 75, 88, 80, 98, 85, 94, 65, 91]
}

sample_df = pd.DataFrame(sample_data)

st.sidebar.header("Data Settings")

uploaded_file = st.sidebar.file_uploader(
    "Upload student CSV file",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.sidebar.success("File uploaded successfully!")
else:
    df = sample_df.copy()
    st.sidebar.info("Showing sample student data.")

subject_columns = ["Maths", "Science", "English", "Computer"]
required_columns = ["Student Name"] + subject_columns + ["Attendance"]

st.subheader("📁 Student Dataset")

if not all(col in df.columns for col in required_columns):
    st.error(
        "CSV must contain these columns: "
        + ", ".join(required_columns)
    )
    st.stop()

for col in subject_columns + ["Attendance"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

if df[required_columns].isnull().any().any():
    st.error("Please check your CSV. Some required values are missing or invalid.")
    st.stop()

if not df[subject_columns + ["Attendance"]].apply(
    lambda column: column.between(0, 100).all()
).all():
    st.error("Marks and attendance must be between 0 and 100.")
    st.stop()

# Calculate performance
df["Average"] = df[subject_columns].mean(axis=1)
df["Result"] = df[subject_columns].ge(35).all(axis=1).map(
    {True: "Pass", False: "Needs Improvement"}
)

def calculate_grade(avg):
    if avg >= 90:
        return "A+"
    elif avg >= 80:
        return "A"
    elif avg >= 70:
        return "B"
    elif avg >= 60:
        return "C"
    elif avg >= 50:
        return "D"
    return "F"

df["Grade"] = df["Average"].apply(calculate_grade)

st.dataframe(df, width="stretch", hide_index=True)

# Performance overview
st.subheader("📈 Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Students", len(df))
col2.metric("Class Average", f"{df['Average'].mean():.1f}%")
col3.metric("Highest Average", f"{df['Average'].max():.1f}%")
col4.metric(
    "Students Passed",
    int((df["Result"] == "Pass").sum())
)

# Subject analysis
st.subheader("📚 Subject-wise Analysis")

subject_averages = df[subject_columns].mean()

st.bar_chart(subject_averages)

# Top performers
st.subheader("🏆 Top Performers")

top_students = df.nlargest(5, "Average")[
    ["Student Name", "Average", "Grade"]
]

st.dataframe(df, width="stretch", hide_index=True)

# Attendance analysis
st.subheader("🗓️ Attendance Overview")

st.bar_chart(
    df.set_index("Student Name")["Attendance"]
)

# Download report
st.subheader("⬇️ Download Analysis Report")

csv_data = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Student Report",
    data=csv_data,
    file_name="student_performance_report.csv",
    mime="text/csv"
)

st.success("Student performance analysis completed!")
