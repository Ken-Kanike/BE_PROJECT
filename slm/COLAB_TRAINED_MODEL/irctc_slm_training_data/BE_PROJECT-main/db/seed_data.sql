-- ====================================================================
-- IRCTC-Query Seed Data (Major Indian Stations & Flagship Trains)
-- ====================================================================

-- 1. Stations (Multilingual names + Coordinates)
INSERT INTO stations (code, name_en, name_hi, name_mr, name_bn, name_te, name_ta, city, state, zone, latitude, longitude, is_major)
VALUES
('MMCT', 'Mumbai Central', 'मुंबई सेंट्रल', 'मुंबई सेंट्रल', 'মুম্বই সেন্ট্রাল', 'ముంబై సెంట్రల్', 'மும்பை சென்ட்ரல்', 'Mumbai', 'Maharashtra', 'WR', 18.9696, 72.8193, true),
('CSMT', 'Chhatrapati Shivaji Maharaj Terminus', 'छत्रपति शिवाजी महाराज टर्मिनस', 'छत्रपती शिवाजी महाराज टर्मिनस', 'ছত্রপতি শিবাজী মহারাজ টার্মিনাস', 'ఛత్రపతి శివాజీ మహారాజ్ టెర్మినస్', 'சத்ரபதி சிவாஜி மகாராஜ் முனையம்', 'Mumbai', 'Maharashtra', 'CR', 18.9401, 72.8354, true),
('NDLS', 'New Delhi', 'नई दिल्ली', 'नवी दिल्ली', 'নতুন দিল্লি', 'న్యూఢిల్లీ', 'புது தில்லி', 'New Delhi', 'Delhi', 'NR', 28.6415, 77.2194, true),
('HWH',  'Howrah Junction', 'हावड़ा जंक्शन', 'हावडा जंक्शन', 'হাওড়া জংশন', 'హౌరా జంక్షన్', 'ஹவுரா சந்திப்பு', 'Kolkata', 'West Bengal', 'ER', 22.5839, 88.3426, true),
('MAS',  'Chennai Central', 'चेन्नई सेंट्रल', 'चेन्नई सेंट्रल', 'চেন্নাই সেন্ট্রাল', 'చెన్నై సెంట్రల్', 'சென்னை சென்ட்ரல்', 'Chennai', 'Tamil Nadu', 'SR', 13.0827, 80.2755, true),
('SBC',  'KSR Bengaluru City', 'केएसआर बेंगलुरु', 'केएसआर बंगळुरू', 'কেএসআর বেঙ্গালুরু', 'క్రాంతివీర సంగొల్లి రాయన్న బెంగళూరు', 'கேஎஸ்ஆர் பெங்களூரு', 'Bengaluru', 'Karnataka', 'SWR', 12.9781, 77.5696, true),
('HYB',  'Hyderabad Deccan', 'हैदराबाद डेक्कन', 'हैदराबाद डेक्कन', 'হায়দরাবাদ ডেকান', 'హైదరాబాద్ డెక్కన్', 'ஹைதராபாத் டெக்கான்', 'Hyderabad', 'Telangana', 'SCR', 17.3920, 78.4684, true),
('PUNE', 'Pune Junction', 'पुणे जंक्शन', 'पुणे जंक्शन', 'পুনে জংশন', 'పుణే జంక్షన్', 'புனே சந்திப்பு', 'Pune', 'Maharashtra', 'CR', 18.5284, 73.8744, true),
('ADI',  'Ahmedabad Junction', 'अहमदाबाद जंक्शन', 'अहमदाबाद जंक्शन', 'আহমেদাবাদ জংশন', 'అహ్మదాబాద్ జంక్షన్', 'அகமதாபாத் சந்திப்பு', 'Ahmedabad', 'Gujarat', 'WR', 23.0225, 72.6015, true),
('BPL',  'Bhopal Junction', 'भोपाल जंक्शन', 'भोपाळ जंक्शन', 'ভোপাল জংশন', 'భోపాల్ జంక్షన్', 'போபால் சந்திப்பு', 'Bhopal', 'Madhya Pradesh', 'WCR', 23.2685, 77.4126, true),
('PNBE', 'Patna Junction', 'पटना जंक्शन', 'पाटणा जंक्शन', 'পাটনা জংশন', 'పాట్నా జంక్షన్', 'பாட்னா சந்திப்பு', 'Patna', 'Bihar', 'ECR', 25.6022, 85.1376, true),
('LKO',  'Lucknow Charbagh', 'लखनऊ चारबाग', 'लखनौ चारबाग', 'লখনউ চারবাগ', 'లక్నో చార్‌బాగ్', 'லக்னோ சார்பாக்', 'Lucknow', 'Uttar Pradesh', 'NR', 26.8322, 80.9234, true),
('JP',   'Jaipur Junction', 'जयपुर जंक्शन', 'जयपूर जंक्शन', 'জয়পুর জংশন', 'జైపూర్ జంక్షన్', 'ஜெய்ப்பூர் சந்திப்பு', 'Jaipur', 'Rajasthan', 'NWR', 26.9196, 75.7878, true)
ON CONFLICT (code) DO NOTHING;

-- 2. Trains
INSERT INTO trains (number, name, type, source_code, destination_code, departure_time, arrival_time, duration_minutes, distance_km, classes_available)
VALUES
('12951', 'Mumbai Rajdhani Express', 'Rajdhani', 'MMCT', 'NDLS', '17:00:00', '08:32:00', 932, 1386.00, ARRAY['3A','2A','1A']),
('12952', 'New Delhi Mumbai Rajdhani', 'Rajdhani', 'NDLS', 'MMCT', '16:55:00', '08:35:00', 940, 1386.00, ARRAY['3A','2A','1A']),
('12301', 'Howrah Rajdhani Express', 'Rajdhani', 'HWH', 'NDLS', '16:50:00', '10:05:00', 1035, 1451.00, ARRAY['3A','2A','1A']),
('12302', 'New Delhi Howrah Rajdhani', 'Rajdhani', 'NDLS', 'HWH', '16:50:00', '09:55:00', 1025, 1451.00, ARRAY['3A','2A','1A']),
('12002', 'Bhopal Shatabdi Express', 'Shatabdi', 'NDLS', 'BPL', '06:00:00', '14:40:00', 520, 707.00, ARRAY['CC','EC']),
('12123', 'Deccan Queen', 'Superfast', 'CSMT', 'PUNE', '17:10:00', '20:25:00', 195, 192.00, ARRAY['2S','CC']),
('12124', 'Deccan Queen Return', 'Superfast', 'PUNE', 'CSMT', '07:15:00', '10:25:00', 190, 192.00, ARRAY['2S','CC']),
('12627', 'Karnataka Express', 'Superfast', 'SBC', 'NDLS', '19:20:00', '09:00:00', 2260, 2409.00, ARRAY['SL','3A','2A','1A']),
('12637', 'Pandian Superfast Express', 'Superfast', 'MAS', 'MDU', '21:40:00', '05:35:00', 475, 497.00, ARRAY['SL','3A','2A','1A'])
ON CONFLICT (number) DO NOTHING;

-- 3. Mock Test User
INSERT INTO users (id, email, phone, full_name, preferred_language)
VALUES
('00000000-0000-0000-0000-000000000001', 'demo.passenger@irctc-query.ai', '+919876543210', 'Rahul Sharma', 'hi')
ON CONFLICT (id) DO NOTHING;
