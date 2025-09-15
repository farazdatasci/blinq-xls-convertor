from flask import Flask, request, render_template, redirect, url_for, send_from_directory
import os
import pandas as pd
from werkzeug.utils import secure_filename

# ✅ Set up paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'converted_csvs')
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

# ✅ Create folders if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ✅ Debug print
print("Working directory:", BASE_DIR)

# ✅ File type check
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ✅ Excel to CSV function
def extract_and_save_csv(excel_path, output_dir):
    base_name = os.path.splitext(os.path.basename(excel_path))[0]
    output_csv_path = os.path.join(output_dir, f"{base_name}.csv")
    print(f"Saving CSV to: {output_csv_path}")  # 🔍 Debug log

    try:
        excel_file = pd.ExcelFile(excel_path)
        sheet_name = excel_file.sheet_names[0]
        df = pd.read_excel(excel_path, sheet_name=sheet_name, header=None)

        df_cleaned = df.dropna(how='all').reset_index(drop=True)
        df_data = df_cleaned.iloc[1:].reset_index(drop=True)

        if 4 in df_data.columns:
            df_data[4] = df_data[4].astype(str).str.replace(',', '', regex=True)
            df_data[4] = pd.to_numeric(df_data[4], errors='coerce')

        df_data.to_csv(output_csv_path, index=False, header=False)

        print(f"CSV saved successfully? {os.path.exists(output_csv_path)}")  # ✅ Check if file was created
        return output_csv_path
    except Exception as e:
        print(f"Error during conversion: {e}")
        return None

# ✅ Upload page
@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        file = request.files.get('file')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            output_csv_path = extract_and_save_csv(filepath, app.config['OUTPUT_FOLDER'])

            if output_csv_path and os.path.exists(output_csv_path):
                return redirect(url_for('download_file', filename=os.path.basename(output_csv_path)))
            else:
                return "Failed to convert the Excel file."

    return render_template('index.html')

# ✅ Download route
@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['OUTPUT_FOLDER'], filename, as_attachment=True)

# ✅ Run the app
if __name__ == '__main__':
    app.run(debug=True)