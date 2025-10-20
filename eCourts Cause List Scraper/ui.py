import streamlit as st
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options
import time
import base64
import io
import pandas as pd
from bs4 import BeautifulSoup
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title="eCourts Cause List Scraper", page_icon="⚖️")
st.title(" eCourts Cause List Scraper")

# ---------- Helper: Extract and Clean Table ----------
def extract_table(html):
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", {"id": "dispTable"})
    rows = []

    if not table:
        return pd.DataFrame()

    for tr in table.find_all("tr"):
        cols = [td.get_text(strip=True).replace("\xa0", " ") for td in tr.find_all(["td", "th"])]
        if any(cols):
            rows.append(cols)

    cleaned_rows = []
    current_section = ""
    for row in rows:
        if len(row) == 1:
            current_section = row[0]
        elif len(row) >= 4:
            cleaned_rows.append([current_section] + row[:4])

    if not cleaned_rows:
        return pd.DataFrame()

    df = pd.DataFrame(cleaned_rows, columns=["Section", "Sr No", "Cases", "Party Name", "Advocate"])
    return df

# ---------- Helper: Save as PDF ----------
def save_pdf(df):
    buffer = io.BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    styleN = styles["BodyText"]  # Normal paragraph style
    elements = []

    # Title
    title = Paragraph("Cause List", styles["Title"])
    elements.append(title)
    elements.append(Spacer(1, 12))

    # Convert DataFrame to list of lists
    data = [df.columns.tolist()] + df.values.tolist()

    # ✅ Wrap each cell's text in Paragraph to enable line wrapping
    wrapped_data = []
    for row in data:
        wrapped_row = [Paragraph(str(cell), styleN) for cell in row]
        wrapped_data.append(wrapped_row)

    # Define table with specific column widths (tweak as needed)
    table = Table(wrapped_data, repeatRows=1, colWidths=[80, 50, 150, 160, 100])

    # Apply table styles
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.whitesmoke]),
    ]))

    elements.append(table)
    pdf.build(elements)
    buffer.seek(0)
    return buffer

# ---------- Selenium Setup ----------
if "driver" not in st.session_state:
    st.info("🚀 Launching browser for first time...")
    chrome_options = Options()
    # chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=chrome_options)
    driver.get("https://services.ecourts.gov.in/ecourtindia_v6/?p=cause_list/")
    st.session_state["driver"] = driver
else:
    driver = st.session_state["driver"]

# ---------- STEP 1: State ----------
time.sleep(2)
state_dropdown = driver.find_element(By.ID, "sess_state_code")
states = [opt.text for opt in Select(state_dropdown).options if opt.text.strip()]
selected_state = st.selectbox("Select State", states)

if st.button("Load Districts"):
    Select(state_dropdown).select_by_visible_text(selected_state)
    time.sleep(2)
    district_dropdown = driver.find_element(By.ID, "sess_dist_code")
    districts = [opt.text for opt in Select(district_dropdown).options if opt.text.strip()]
    st.session_state["districts"] = districts

# ---------- STEP 2: District ----------
if "districts" in st.session_state:
    selected_district = st.selectbox("Select District", st.session_state["districts"])
    if st.button("Load Complexes"):
        Select(driver.find_element(By.ID, "sess_dist_code")).select_by_visible_text(selected_district)
        time.sleep(2)
        complex_dropdown = driver.find_element(By.ID, "court_complex_code")
        complexes = [opt.text for opt in Select(complex_dropdown).options if opt.text.strip()]
        st.session_state["complexes"] = complexes

# ---------- STEP 3: Complex ----------
if "complexes" in st.session_state:
    selected_complex = st.selectbox("Select Complex", st.session_state["complexes"])
    if st.button("Load Courts"):
        Select(driver.find_element(By.ID, "court_complex_code")).select_by_visible_text(selected_complex)
        time.sleep(2)
        court_dropdown = driver.find_element(By.ID, "CL_court_no")
        courts = [opt.text for opt in Select(court_dropdown).options if opt.text.strip()]
        st.session_state["courts"] = courts

# ---------- STEP 4: Court ----------
if "courts" in st.session_state:
    selected_court = st.selectbox("Select Court", st.session_state["courts"])
    if st.button("Show Captcha"):
        Select(driver.find_element(By.ID, "CL_court_no")).select_by_visible_text(selected_court)
        time.sleep(2)
        captcha_img = driver.find_element(By.ID, "captcha_image")
        captcha_src = captcha_img.screenshot_as_png
        st.session_state["captcha_image"] = base64.b64encode(captcha_src).decode()

# ---------- STEP 5: Captcha ----------
if "captcha_image" in st.session_state:
    st.image(base64.b64decode(st.session_state["captcha_image"]), caption="Enter Captcha Below:")
    captcha_text = st.text_input("Enter Captcha")
    date_input = st.date_input("Select Date for Cause List")
    case_type = st.radio("Select Case Type", ["Civil", "Criminal"])

    if st.button("Download Cause List PDF"):
        try:
            # Fill captcha
            captcha_box = driver.find_element(By.ID, "cause_list_captcha_code")
            captcha_box.clear()
            captcha_box.send_keys(captcha_text)

            # Fill date
            date_field = driver.find_element(By.ID, "causelist_date")
            date_field.clear()
            date_field.send_keys(date_input.strftime("%d-%m-%Y"))

            # Choose Civil/Criminal button
            if case_type == "Civil":
                civil_btn = driver.find_element(By.XPATH, "//button[contains(@onclick, \"submit_causelist('civ')\")]")
                driver.execute_script("arguments[0].click();", civil_btn)
            else:
                criminal_btn = driver.find_element(By.XPATH, "//button[contains(@onclick, \"submit_causelist('cri')\")]")
                driver.execute_script("arguments[0].click();", criminal_btn)

            st.info("🚀 Submitted form, waiting for cause list...")
            time.sleep(6)

            # Try PDF link first
            pdf_link = None
            try:
                pdf_link = driver.find_element(By.XPATH, "//a[contains(@href, '.pdf')]").get_attribute("href")
            except:
                pass

            if pdf_link:
                st.success("✅ Cause List PDF found!")
                st.markdown(f"[📄 Open Cause List PDF]({pdf_link})")
            else:
                html = driver.page_source
                df = extract_table(html)

                if not df.empty:
                    st.success("✅ Cause list table data extracted successfully!")
                    st.dataframe(df)

                    buffer = save_pdf(df)
                    st.download_button(
                        label="📄 Download Cause List (PDF)",
                        data=buffer,
                        file_name="cause_list.pdf",
                        mime="application/pdf"
                    )
                else:
                    st.error("❌ No table found — possibly invalid CAPTCHA or no data for that date.")

        except Exception as e:
            st.error(f"❌ Error while downloading: {e}")


# import streamlit as st
# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import Select
# from selenium.webdriver.chrome.options import Options
# import time
# import base64
# import os

# st.set_page_config(page_title="eCourts Cause List Scraper", page_icon="⚖️")
# st.title("⚖️ eCourts Cause List Scraper")

# # ---------- Initialize Selenium Once ----------
# if "driver" not in st.session_state:
#     st.info("🚀 Launching browser for first time...")
#     chrome_options = Options()
#     chrome_options.add_argument("--headless")  # comment this if you want visible browser
#     chrome_options.add_argument("--no-sandbox")
#     chrome_options.add_argument("--disable-dev-shm-usage")

#     service = Service()
#     # driver = webdriver.Chrome(service=service, options=chrome_options)
#     options = Options()
#     # options.add_argument("--headless=new")  # optional: run without visible browser
#     driver = webdriver.Chrome(options=options)
#     driver.get("https://services.ecourts.gov.in/ecourtindia_v6/?p=cause_list/")
#     st.session_state["driver"] = driver
# else:
#     driver = st.session_state["driver"]

# # ---------- STEP 1: State ----------
# time.sleep(2)
# state_dropdown = driver.find_element(By.ID, "sess_state_code")
# states = [opt.text for opt in Select(state_dropdown).options if opt.text.strip()]
# selected_state = st.selectbox("Select State", states)

# if st.button("Load Districts"):
#     Select(state_dropdown).select_by_visible_text(selected_state)
#     time.sleep(2)
#     district_dropdown = driver.find_element(By.ID, "sess_dist_code")
#     districts = [opt.text for opt in Select(district_dropdown).options if opt.text.strip()]
#     st.session_state["districts"] = districts

# # ---------- STEP 2: District ----------
# if "districts" in st.session_state:
#     selected_district = st.selectbox("Select District", st.session_state["districts"])
#     if st.button("Load Complexes"):
#         Select(driver.find_element(By.ID, "sess_dist_code")).select_by_visible_text(selected_district)
#         time.sleep(2)
#         complex_dropdown = driver.find_element(By.ID, "court_complex_code")
#         complexes = [opt.text for opt in Select(complex_dropdown).options if opt.text.strip()]
#         st.session_state["complexes"] = complexes

# # ---------- STEP 3: Complex ----------
# if "complexes" in st.session_state:
#     selected_complex = st.selectbox("Select Complex", st.session_state["complexes"])
#     if st.button("Load Courts"):
#         Select(driver.find_element(By.ID, "court_complex_code")).select_by_visible_text(selected_complex)
#         time.sleep(2)
#         court_dropdown = driver.find_element(By.ID, "CL_court_no")
#         courts = [opt.text for opt in Select(court_dropdown).options if opt.text.strip()]
#         st.session_state["courts"] = courts

# # ---------- STEP 4: Court ----------
# if "courts" in st.session_state:
#     selected_court = st.selectbox("Select Court", st.session_state["courts"])
#     if st.button("Show Captcha"):
#         Select(driver.find_element(By.ID, "CL_court_no")).select_by_visible_text(selected_court)
#         time.sleep(2)
#         captcha_img = driver.find_element(By.ID, "captcha_image")
#         captcha_src = captcha_img.screenshot_as_png
#         st.session_state["captcha_image"] = base64.b64encode(captcha_src).decode()

# # ---------- STEP 5: Captcha ----------
# if "captcha_image" in st.session_state:
#     st.image(base64.b64decode(st.session_state["captcha_image"]), caption="Enter Captcha Below:")
#     captcha_text = st.text_input("Enter Captcha")
#     case_type = st.radio("Select Case Type", ["Civil", "Criminal"])

#     if st.button("Proceed"):
#         st.session_state["captcha_text"] = captcha_text
#         st.session_state["case_type"] = case_type

# # ---------- STEP 6: Date + Download ----------
# if "captcha_text" in st.session_state:
#     st.info("Now select date and download the Cause List.")
#     date_input = st.date_input("Select Date for Cause List")
#     if st.button("Download Cause List PDF"):
#         try:
#             # Fill captcha
#             driver.find_element(By.ID, "cause_list_captcha_code").clear()
#             driver.find_element(By.ID, "cause_list_captcha_code").send_keys(st.session_state["captcha_text"])

#             # Select Civil/Criminal
#             if st.session_state["case_type"] == "Civil":
#                 driver.find_element(By.ID, "rad_civil").click()
#             else:
#                 driver.find_element(By.ID, "rad_criminal").click()

#             # Select Date
#             driver.find_element(By.ID, "from_date").clear()
#             driver.find_element(By.ID, "from_date").send_keys(date_input.strftime("%d-%m-%Y"))

#             # Click Submit Button
#             driver.find_element(By.ID, "submitbutton").click()
#             time.sleep(5)

#             # Download PDF
#             download_link = driver.find_element(By.XPATH, "//a[contains(@href, 'pdf')]").get_attribute("href")
#             pdf_data = driver.execute_script(
#                 "return fetch(arguments[0]).then(res => res.blob()).then(b => b.arrayBuffer())",
#                 download_link
#             )

#             # Save PDF file
#             file_path = os.path.join(os.getcwd(), "cause_list.pdf")
#             with open(file_path, "wb") as f:
#                 f.write(pdf_data)

#             st.success("✅ Cause List PDF downloaded successfully!")
#             st.download_button("📄 Download Cause List", data=open(file_path, "rb"), file_name="cause_list.pdf")

#         except Exception as e:
#             st.error(f"❌ Error while downloading: {e}")
