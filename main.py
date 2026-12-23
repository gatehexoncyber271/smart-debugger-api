from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI(
    title="SmartLog & Auto-Fixer API",
    description="Instant code error & stack trace analyzer for Python and Web Developers. Finds exact error line and provides fix suggestions.",
    version="1.0.0"
)

class ErrorRequest(BaseModel):
    error_log: str
    language: str = "python"

ERROR_DATABASE = {
    "IndentationError": {
        "cause": "কোডের লাইনের শুরুতে স্পেস (Space) বা ট্যাব (Tab) কম-বেশি হয়েছে।",
        "fix": "if, for, def বা else-এর পরের লাইনে ঠিক ৪টি স্পেস (4 spaces) দিন এবং Tab ও Space একসাথে মেশাবেন না।"
    },
    "SyntaxError": {
        "cause": "ব্র্যাকেট (), কোলন (:), বা কোটেশন চিহ্ন (' ') ঠিকমতো বন্ধ করা হয়নি।",
        "fix": "এরর দেখানো লাইন এবং তার ঠিক আগের লাইনের শেষে কোলন (:) এবং ব্র্যাকেট ঠিক আছে কি না চেক করুন।"
    },
    "NameError": {
        "cause": "এমন কোনো ভেরিয়েবল বা ফাংশন ব্যবহার করা হয়েছে যা আগে তৈরি (Define) করা হয়নি বা বানান ভুল হয়েছে।",
        "fix": "ভেরিয়েবলের বানান চেক করুন এবং ব্যবহারের আগে সেটির মান নির্ধারণ করুন।"
    },
    "TypeError": {
        "cause": "ভিন্ন ধরনের ডাটা টাইপ (যেমন: টেক্সট/String-এর সাথে সংখ্যা/Integer) একসাথে যোগ বা তুলনা করা হচ্ছে।",
        "fix": "str() অথবা int() ব্যবহার করে ডাটা টাইপ একই রকম করে নিন।"
    },
    "KeyError": {
        "cause": "ডিকশনারিতে (Dictionary) যে কী (Key) খোঁজা হচ্ছে তা নেই।",
        "fix": "data['key']-এর বদলে data.get('key', 'default') ব্যবহার করুন।"
    },
    "IndexError": {
        "cause": "লিস্টে যতগুলো আইটেম আছে, তার চেয়ে বড় ইনডেক্স নম্বর দিয়ে খোঁজা হচ্ছে।",
        "fix": "আইটেম নেওয়ার আগে if len(my_list) > index: দিয়ে চেক বসান।"
    },
    "ZeroDivisionError": {
        "cause": "কোনো সংখ্যাকে শূন্য (0) দিয়ে ভাগ করার চেষ্টা করা হয়েছে।",
        "fix": "ভাগ করার আগে if divisor != 0: শর্ত যোগ করুন।"
    },
    "ModuleNotFoundError": {
        "cause": "প্রয়োজনীয় পাইথন লাইব্রেরিটি ইনস্টল করা নেই।",
        "fix": "টার্মিনালে 'pip install <library_name>' লিখে ইনস্টল করুন বা requirements.txt ফাইলে যোগ করুন।"
    },
    "AttributeError": {
        "cause": "ভেরিয়েবলটির মান None হয়ে আছে অথবা ওই অবজেক্টে এই ফাংশনটি নেই।",
        "fix": "ফাংশন কল করার আগে if obj is not None: চেক করুন।"
    },
    "502 Bad Gateway": {
        "cause": "সার্ভার চালু হতে পারছে না অথবা Start Command-এ পোর্ট বা হাইফেন ভুল আছে।",
        "fix": "uvicorn main:app --host 0.0.0.0 --port 10000 কমান্ডটি ঠিক আছে কি না যাচাই করুন।"
    }
}

@app.get("/")
def home():
    return {"status": "SmartLog & Auto-Fixer API is Live!"}

@app.post("/fix-error")
def analyze_and_fix(req: ErrorRequest):
    # কোন ফাইলের কত নম্বর লাইনে ভুল হয়েছে তা বের করা
    line_matches = re.findall(r'File "(.*?)", line (\d+)', req.error_log)
    if line_matches:
        file_name, line_num = line_matches[-1]
        location = f"File: {file_name} | Line: {line_num}"
    else:
        location = "Exact line not found in trace (Check top line of error)"

    detected_type = "RuntimeError"
    cause = "অজানা রানটাইম এরর বা ইনপুট ডাটায় সমস্যা রয়েছে।"
    solution = "এরর মেসেজের একদম নিচের লাইনটি পড়ুন এবং ইনপুট ভেরিয়েবলগুলো প্রিন্ট করে দেখুন।"

    for err_name, details in ERROR_DATABASE.items():
        if err_name.lower() in req.error_log.lower():
            detected_type = err_name
            cause = details["cause"]
            solution = details["fix"]
            break

    return {
        "status": "success",
        "language": req.language,
        "error_type": detected_type,
        "exact_location": location,
        "why_it_happened": cause,
        "how_to_fix": solution
    }
