import datetime as dt
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Uber ou Lyft à Boston ?', page_icon='🚕')


@st.cache_resource
def charger():
    return joblib.load('modele_prix.joblib')


infos = charger()


def creer_variables(X):
    """Même transformation que dans le notebook."""
    X = X.copy()
    local = pd.to_datetime(X.pop('datetime')).dt.tz_localize('UTC').dt.tz_convert('America/New_York')
    heure, jour = local.dt.hour, local.dt.dayofweek
    for nom in ['partage', 'xl', 'premium']:
        X[f'est_{nom}'] = X['name'].isin(infos[nom]).astype(int)
        X[f'distance_{nom}'] = X[f'est_{nom}'] * X['distance']
    X['heure_sin'] = np.sin(2 * np.pi * heure / 24)
    X['heure_cos'] = np.cos(2 * np.pi * heure / 24)
    X['weekend'] = (jour >= 5).astype(int)
    X['heure_pointe'] = ((jour < 5) & heure.isin([7, 8, 9, 16, 17, 18, 19])).astype(int)
    X['nuit'] = ((heure >= 22) | (heure < 6)).astype(int)
    X['pluie'] = (X['precipIntensity'] > 0).astype(int)
    return X


st.title('Uber ou Lyft à Boston ?')
st.write('Estimez le prix de votre course avant de commander.')

quartiers = sorted({s for s, _ in infos['distances']})
c1, c2 = st.columns(2)
depart = c1.selectbox('Départ', quartiers)
# Seules les destinations présentes dans les données sont proposées
arrivees = sorted(d for s, d in infos['distances'] if s == depart)
arrivee = c2.selectbox('Arrivée', arrivees)
distance = st.slider('Distance (miles)', 0.1, 8.0, float(np.clip(round(infos['distances'][(depart, arrivee)], 1), 0.1, 8.0)), 0.1,
                     key=f'distance-{depart}-{arrivee}', help='Par défaut : distance médiane observée sur ce trajet.')
c3, c4 = st.columns(2)
jour = c3.date_input('Date', dt.date(2018, 12, 14), format='DD/MM/YYYY')
heure = c4.slider('Heure (Boston)', 0, 23, 18)

meteo = dict(infos['meteo'])
with st.expander('Météo (facultatif)'):
    celsius = st.slider('Température (°C)', -10, 20, int(round((meteo['temperature'] - 32) * 5 / 9)))
    meteo['temperature'] = celsius * 9 / 5 + 32
    meteo['precipIntensity'] = 0.05 if st.checkbox('Il pleut') else 0.0

utc = pd.Timestamp(dt.datetime.combine(jour, dt.time(heure))).tz_localize(
    'America/New_York', nonexistent='shift_forward', ambiguous=False).tz_convert('UTC').tz_localize(None)
offres = list(infos['plateforme'])
X = pd.DataFrame([{'name': n, 'source': depart, 'destination': arrivee, 'distance': distance, 'datetime': utc, **meteo} for n in offres])
prix = pd.Series(infos['modele'].predict(creer_variables(X)), index=offres).clip(lower=0)

gamme = st.radio('Gamme', list(infos['equivalences']), index=1, horizontal=True)
uber, lyft = infos['equivalences'][gamme]
k1, k2 = st.columns(2)
for col, n in [(k1, uber), (k2, lyft)]:
    col.metric(n if n.startswith(infos['plateforme'][n]) else f"{infos['plateforme'][n]} {n}", f'{prix[n]:.2f} USD')
    f = infos['fourchette'][n]
    col.caption(f"8 fois sur 10, entre {max(prix[n] + f['bas'], 0):.2f} et {prix[n] + f['haut']:.2f} USD")
ecart = abs(prix[uber] - prix[lyft])
if ecart < 0.25:
    st.info('Les deux services sont au même prix, à 0,25 USD près.')
else:
    st.success(f"**{'Uber' if prix[uber] < prix[lyft] else 'Lyft'}** serait moins cher de {ecart:.2f} USD.")

st.subheader('Toutes les offres')
tableau = pd.DataFrame({'Offre': offres, 'Plateforme': [infos['plateforme'][n] for n in offres], 'Prix estimé (USD)': prix.round(2).values})
st.dataframe(tableau.sort_values('Prix estimé (USD)'), hide_index=True)
st.caption('Modèle entraîné sur des prix de novembre et décembre 2018, hors majoration en temps réel. À titre pédagogique.')
