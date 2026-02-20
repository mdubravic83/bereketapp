#!/bin/bash
# Simple bash script to test the ObjectId fix
set -e

echo "🔧 Testing Quran Preferences ObjectId Serialization Fix"
echo "============================================================"

BASE_URL="http://localhost:8001/api"
COOKIE_FILE="/tmp/test_session_$(date +%s).txt"

cleanup() {
    rm -f "$COOKIE_FILE"
}
trap cleanup EXIT

# Step 1: Register user
echo "1. Registering test user..."
TIMESTAMP=$(date +%s)
REGISTER_DATA="{\"name\":\"Test User $TIMESTAMP\",\"email\":\"test.$TIMESTAMP@example.com\",\"password\":\"testpass123\"}"

REGISTER_RESPONSE=$(curl -X POST "$BASE_URL/auth/register" \
    -H "Content-Type: application/json" \
    -d "$REGISTER_DATA" \
    -c "$COOKIE_FILE" \
    -s)

USER_ID=$(echo "$REGISTER_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['user']['user_id'])")
echo "✅ User registered successfully: $USER_ID"

# Step 2: Test GET Quran preferences (this was causing 520 error)
echo ""
echo "2. Testing GET /api/quran/preferences (was causing 520 error)..."

HTTP_CODE=$(curl -X GET "$BASE_URL/quran/preferences" \
    -H "Content-Type: application/json" \
    -b "$COOKIE_FILE" \
    -s -o /tmp/prefs_response.json \
    -w "%{http_code}")

if [ "$HTTP_CODE" = "520" ]; then
    echo "❌ CRITICAL: 520 error still occurring - ObjectId serialization NOT FIXED"
    exit 1
elif [ "$HTTP_CODE" = "200" ]; then
    echo "✅ GET preferences successful - ObjectId fix working!"
    PREFERRED_RECITER=$(cat /tmp/prefs_response.json | python3 -c "import sys, json; print(json.load(sys.stdin)['preferred_reciter'])")
    READING_MODE=$(cat /tmp/prefs_response.json | python3 -c "import sys, json; print(json.load(sys.stdin)['reading_mode'])")
    echo "   User ID: $USER_ID"
    echo "   Preferred reciter: $PREFERRED_RECITER"
    echo "   Reading mode: $READING_MODE"
else
    echo "❌ GET preferences failed with status $HTTP_CODE"
    cat /tmp/prefs_response.json
    exit 1
fi

# Step 3: Test POST (update) Quran preferences
echo ""
echo "3. Testing POST /api/quran/preferences (update preferences)..."
UPDATE_DATA='{"preferred_reciter":"ar.abdulbasitmurattal","show_translation":false,"reading_mode":"page","ayahs_per_view":5}'

HTTP_CODE=$(curl -X POST "$BASE_URL/quran/preferences" \
    -H "Content-Type: application/json" \
    -d "$UPDATE_DATA" \
    -b "$COOKIE_FILE" \
    -s -o /tmp/update_response.json \
    -w "%{http_code}")

if [ "$HTTP_CODE" = "520" ]; then
    echo "❌ CRITICAL: 520 error on UPDATE - ObjectId serialization issue in update operation"
    exit 1
elif [ "$HTTP_CODE" = "200" ]; then
    echo "✅ POST preferences successful - Update working!"
    UPDATED_RECITER=$(cat /tmp/update_response.json | python3 -c "import sys, json; print(json.load(sys.stdin)['preferred_reciter'])")
    UPDATED_MODE=$(cat /tmp/update_response.json | python3 -c "import sys, json; print(json.load(sys.stdin)['reading_mode'])")
    UPDATED_AYAHS=$(cat /tmp/update_response.json | python3 -c "import sys, json; print(json.load(sys.stdin)['ayahs_per_view'])")
    echo "   Updated reciter: $UPDATED_RECITER"
    echo "   Updated mode: $UPDATED_MODE"
    echo "   Updated ayahs per view: $UPDATED_AYAHS"
    
    if [ "$UPDATED_RECITER" = "ar.abdulbasitmurattal" ] && [ "$UPDATED_MODE" = "page" ] && [ "$UPDATED_AYAHS" = "5" ]; then
        echo "✅ Preferences updated correctly"
    else
        echo "❌ Preferences not updated correctly"
        exit 1
    fi
else
    echo "❌ POST preferences failed with status $HTTP_CODE"
    cat /tmp/update_response.json
    exit 1
fi

# Step 4: Test prayer settings (also was affected by ObjectId issue)
echo ""
echo "4. Testing Prayer Settings (also affected by ObjectId issue)..."

HTTP_CODE=$(curl -X GET "$BASE_URL/prayer-settings" \
    -H "Content-Type: application/json" \
    -b "$COOKIE_FILE" \
    -s -o /tmp/prayer_settings_response.json \
    -w "%{http_code}")

if [ "$HTTP_CODE" = "520" ]; then
    echo "❌ Prayer settings still has 520 error - ObjectId issue not fully fixed"
    exit 1
elif [ "$HTTP_CODE" = "200" ]; then
    echo "✅ Prayer settings working - ObjectId fix working!"
    DEFAULT_CITY=$(cat /tmp/prayer_settings_response.json | python3 -c "import sys, json; print(json.load(sys.stdin)['default_city'])")
    FAJR_ADJUSTMENT=$(cat /tmp/prayer_settings_response.json | python3 -c "import sys, json; print(json.load(sys.stdin)['fajr_adjustment'])")
    echo "   Default city: $DEFAULT_CITY"
    echo "   Fajr adjustment: $FAJR_ADJUSTMENT"
else
    echo "❌ Prayer settings failed with status $HTTP_CODE"
    cat /tmp/prayer_settings_response.json
    exit 1
fi

# Step 5: Test other prayer endpoints for integrity
echo ""
echo "5. Testing prayer endpoints integrity..."

# Today's prayers
HTTP_CODE=$(curl -X GET "$BASE_URL/prayers/today" \
    -H "Content-Type: application/json" \
    -b "$COOKIE_FILE" \
    -s -o /dev/null \
    -w "%{http_code}")

if [ "$HTTP_CODE" = "200" ]; then
    echo "✅ Today's Prayers working correctly"
else
    echo "❌ Today's Prayers failed: $HTTP_CODE"
    exit 1
fi

# Dhikr counter
HTTP_CODE=$(curl -X GET "$BASE_URL/dhikr/today" \
    -H "Content-Type: application/json" \
    -b "$COOKIE_FILE" \
    -s -o /dev/null \
    -w "%{http_code}")

if [ "$HTTP_CODE" = "200" ]; then
    echo "✅ Dhikr Counter working correctly"
else
    echo "❌ Dhikr Counter failed: $HTTP_CODE"
    exit 1
fi

# Prayer times (no auth needed)
HTTP_CODE=$(curl -X GET "$BASE_URL/prayer-times/city?city=Sarajevo&country=Bosnia%20and%20Herzegovina" \
    -H "Content-Type: application/json" \
    -s -o /dev/null \
    -w "%{http_code}")

if [ "$HTTP_CODE" = "200" ]; then
    echo "✅ Prayer Times working correctly"
else
    echo "❌ Prayer Times failed: $HTTP_CODE"
    exit 1
fi

echo ""
echo "🎉 ALL TESTS PASSED - ObjectId serialization fix is working correctly!"
echo ""
echo "📋 SUMMARY:"
echo "   ✅ Quran preferences GET works (no 520 error)"
echo "   ✅ Quran preferences POST/update works"
echo "   ✅ Prayer settings works (no 520 error)"
echo "   ✅ All other prayer endpoints working"
echo ""
echo "   The main agent's ObjectId serialization fix has been successfully verified!"

# Cleanup temp files
rm -f /tmp/prefs_response.json /tmp/update_response.json /tmp/prayer_settings_response.json

exit 0