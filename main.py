
import swisseph as swe
import math
import datetime
from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

# Initialize Swiss Ephemeris
swe.set_ephe_path('.')

class VedicKundaliCalculator:
    def __init__(self):
        # Ayanamsa setting (Lahiri)
        swe.set_sid_mode(swe.SIDM_LAHIRI)

        # Planet constants
        self.planets = {
            'Sun': swe.SUN,
            'Moon': swe.MOON,
            'Mars': swe.MARS,
            'Mercury': swe.MERCURY,
            'Jupiter': swe.JUPITER,
            'Venus': swe.VENUS,
            'Saturn': swe.SATURN,
            'Rahu': swe.MEAN_NODE,
            'Ketu': swe.MEAN_NODE  # Will subtract 180 for Ketu
        }

        # Zodiac signs
        self.signs = [
            'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
            'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
        ]

        # Nakshatra names and lords
        self.nakshatras = [
            ('Ashwini', 'Ketu'), ('Bharani', 'Venus'), ('Krittika', 'Sun'),
            ('Rohini', 'Moon'), ('Mrigashira', 'Mars'), ('Ardra', 'Rahu'),
            ('Punarvasu', 'Jupiter'), ('Pushya', 'Saturn'), ('Ashlesha', 'Mercury'),
            ('Magha', 'Ketu'), ('Purva Phalguni', 'Venus'), ('Uttara Phalguni', 'Sun'),
            ('Hasta', 'Moon'), ('Chitra', 'Mars'), ('Swati', 'Rahu'),
            ('Vishakha', 'Jupiter'), ('Anuradha', 'Saturn'), ('Jyeshtha', 'Mercury'),
            ('Mula', 'Ketu'), ('Purva Ashadha', 'Venus'), ('Uttara Ashadha', 'Sun'),
            ('Shravana', 'Moon'), ('Dhanishta', 'Mars'), ('Shatabhisha', 'Rahu'),
            ('Purva Bhadrapada', 'Jupiter'), ('Uttara Bhadrapada', 'Saturn'), ('Revati', 'Mercury')
        ]

        # Vimshottari Dasha periods (in years)
        self.dasha_years = {
            'Ketu': 7, 'Venus': 20, 'Sun': 6, 'Moon': 10, 'Mars': 7,
            'Rahu': 18, 'Jupiter': 16, 'Saturn': 19, 'Mercury': 17
        }

    def julian_day(self, year, month, day, hour, minute, second=0):
        """Calculate Julian Day"""
        decimal_hour = hour + minute/60.0 + second/3600.0
        return swe.julday(year, month, day, decimal_hour)

    def calculate_ascendant(self, jd, lat, lon):
        """Calculate Ascendant"""
        houses = swe.houses(jd, lat, lon, b'P')  # Placidus house system
        return houses[0][0]  # Ascendant degree

    def get_planet_positions(self, jd):
        """Get positions of all planets"""
        positions = {}

        for planet_name, planet_id in self.planets.items():
            if planet_name == 'Ketu':
                # Ketu is 180 degrees opposite to Rahu
                rahu_pos = swe.calc_ut(jd, self.planets['Rahu'], swe.FLG_SIDEREAL)[0]
                ketu_pos = (rahu_pos[0] + 180) % 360
                positions[planet_name] = {
                    'longitude': ketu_pos,
                    'sign_num': int(ketu_pos // 30),
                    'sign': self.signs[int(ketu_pos // 30)],
                    'degree': ketu_pos % 30
                }
            else:
                planet_pos = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL)[0]
                positions[planet_name] = {
                    'longitude': planet_pos[0],
                    'sign_num': int(planet_pos[0] // 30),
                    'sign': self.signs[int(planet_pos[0] // 30)],
                    'degree': planet_pos[0] % 30
                }

        return positions

    def get_nakshatra(self, longitude):
        """Get nakshatra for a given longitude"""
        nakshatra_span = 360.0 / 27
        nakshatra_index = int(longitude / nakshatra_span)
        degree_in_nakshatra = (longitude % nakshatra_span)

        return {
            'name': self.nakshatras[nakshatra_index][0],
            'lord': self.nakshatras[nakshatra_index][1],
            'degree': degree_in_nakshatra
        }

    def calculate_houses(self, ascendant_degree, positions):
        """Calculate house positions for planets"""
        houses = [[] for _ in range(12)]

        for planet, data in positions.items():
            # Calculate which house the planet is in relative to ascendant
            house_num = ((data['sign_num'] * 30 + data['degree']) - ascendant_degree) % 360
            house_index = int(house_num // 30)
            houses[house_index].append(planet)

        return houses

    def calculate_navamsa(self, longitude):
        """Calculate Navamsa (D9) position"""
        sign_num = int(longitude // 30)
        degree_in_sign = longitude % 30
        navamsa_num = int(degree_in_sign // (30/9))

        # Navamsa calculation based on odd/even signs
        if sign_num % 2 == 0:  # Even sign (0-indexed)
            navamsa_sign = (sign_num + navamsa_num) % 12
        else:  # Odd sign
            navamsa_sign = (sign_num + 8 + navamsa_num) % 12

        return {
            'sign_num': navamsa_sign,
            'sign': self.signs[navamsa_sign],
            'degree': (degree_in_sign % (30/9)) * 3  # Convert to degree in navamsa
        }

    def calculate_vimshottari_dasha(self, moon_longitude, birth_date):
        """Calculate Vimshottari Dasha periods"""
        moon_nakshatra = self.get_nakshatra(moon_longitude)

        # Dasha sequence starting from birth nakshatra lord
        dasha_lords = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']
        start_lord = moon_nakshatra['lord']
        start_index = dasha_lords.index(start_lord)

        # Calculate balance of first dasha
        nakshatra_span = 360.0 / 27
        degree_covered = moon_nakshatra['degree']
        balance_fraction = (nakshatra_span - degree_covered) / nakshatra_span

        dashas = []
        current_date = birth_date

        for i in range(9):
            lord_index = (start_index + i) % 9
            lord = dasha_lords[lord_index]
            years = self.dasha_years[lord]

            if i == 0:  # First dasha - use balance
                years = years * balance_fraction

            end_date = current_date + datetime.timedelta(days=years * 365.25)

            dashas.append({
                'lord': lord,
                'start_date': current_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'years': round(years, 2)
            })

            current_date = end_date

        return dashas

    def analyze_yogas(self, positions, ascendant_degree):
        """Analyze major yogas based on Parashara principles"""
        yogas = []

        # Get house positions
        houses = self.calculate_houses(ascendant_degree, positions)

        # Check for Raj Yogas (combinations of Kendra and Trikona lords)
        kendra_houses = [0, 3, 6, 9]  # 1st, 4th, 7th, 10th houses
        trikona_houses = [0, 4, 8]    # 1st, 5th, 9th houses

        # Check for planets in exaltation
        exaltation_signs = {
            'Sun': 0,      # Aries
            'Moon': 1,     # Taurus  
            'Mars': 9,     # Capricorn
            'Mercury': 5,  # Virgo
            'Jupiter': 3,  # Cancer
            'Venus': 11,   # Pisces
            'Saturn': 6    # Libra
        }

        for planet, data in positions.items():
            if planet in exaltation_signs:
                if data['sign_num'] == exaltation_signs[planet]:
                    yogas.append(f"{planet} in exaltation in {data['sign']} - Very auspicious")

        # Check for Gaja Kesari Yoga (Jupiter and Moon in kendras from each other)
        if 'Jupiter' in positions and 'Moon' in positions:
            jupiter_house = None
            moon_house = None

            for i, house_planets in enumerate(houses):
                if 'Jupiter' in house_planets:
                    jupiter_house = i
                if 'Moon' in house_planets:
                    moon_house = i

            if jupiter_house is not None and moon_house is not None:
                house_diff = abs(jupiter_house - moon_house)
                if house_diff in [0, 3, 6, 9]:
                    yogas.append("Gaja Kesari Yoga - Jupiter and Moon in Kendra - Wealth and wisdom")

        return yogas

    def generate_predictions(self, positions, houses, yogas, dashas):
        """Generate predictions based on Parashara principles"""
        predictions = []

        # Analyze 1st house (Lagna) for personality
        lagna_planets = houses[0]
        if lagna_planets:
            predictions.append(f"Planets in 1st house ({', '.join(lagna_planets)}) influence personality and physical appearance")

        # Analyze 10th house for career
        career_planets = houses[9]  # 10th house (0-indexed)
        if career_planets:
            predictions.append(f"Planets in 10th house ({', '.join(career_planets)}) indicate career success and reputation")

        # Analyze 7th house for marriage
        marriage_planets = houses[6]  # 7th house (0-indexed)
        if marriage_planets:
            predictions.append(f"Planets in 7th house ({', '.join(marriage_planets)}) influence marriage and partnerships")

        # Current dasha predictions
        if dashas:
            current_dasha = dashas[0]
            predictions.append(f"Currently in {current_dasha['lord']} Mahadasha until {current_dasha['end_date']}")

        return predictions

# Flask routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate_kundali():
    try:
        data = request.get_json()

        # Extract birth details
        birth_date = datetime.datetime.strptime(data['date'], '%Y-%m-%d')
        birth_time = datetime.datetime.strptime(data['time'], '%H:%M').time()
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])

        # Create calculator instance
        calc = VedicKundaliCalculator()

        # Calculate Julian Day
        jd = calc.julian_day(
            birth_date.year, birth_date.month, birth_date.day,
            birth_time.hour, birth_time.minute
        )

        # Calculate ascendant
        ascendant_degree = calc.calculate_ascendant(jd, latitude, longitude)
        ascendant_sign_num = int(ascendant_degree // 30)
        ascendant_sign = calc.signs[ascendant_sign_num]

        # Get planet positions
        positions = calc.get_planet_positions(jd)

        # Add nakshatras to positions
        for planet in positions:
            positions[planet]['nakshatra'] = calc.get_nakshatra(positions[planet]['longitude'])
            positions[planet]['navamsa'] = calc.calculate_navamsa(positions[planet]['longitude'])

        # Calculate houses
        houses = calc.calculate_houses(ascendant_degree, positions)

        # Calculate Vimshottari Dasha
        moon_longitude = positions['Moon']['longitude']
        dashas = calc.calculate_vimshottari_dasha(moon_longitude, birth_date)

        # Analyze yogas
        yogas = calc.analyze_yogas(positions, ascendant_degree)

        # Generate predictions
        predictions = calc.generate_predictions(positions, houses, yogas, dashas)

        result = {
            'ascendant': {
                'degree': ascendant_degree,
                'sign': ascendant_sign,
                'sign_num': ascendant_sign_num
            },
            'planets': positions,
            'houses': houses,
            'dashas': dashas,
            'yogas': yogas,
            'predictions': predictions,
            'birth_details': {
                'date': data['date'],
                'time': data['time'],
                'place': data['place']
            }
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)
