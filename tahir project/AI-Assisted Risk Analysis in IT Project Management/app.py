from flask import Flask, render_template, request, jsonify, send_file
import sqlite3
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import os
import json
import re

app = Flask(__name__)

# Configuration
DATABASE_PATH = 'database/risks.db'
UPLOAD_FOLDER = 'static/uploads'
EXPORT_FOLDER = 'exports'

# Ensure directories exist
for folder in ['database', 'static/uploads', 'exports', 'static/css', 'static/js', 'templates']:
    os.makedirs(folder, exist_ok=True)

# Initialize database
def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS risks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            cause TEXT,
            consequence TEXT,
            likelihood INTEGER,
            impact INTEGER,
            risk_type TEXT,
            risk_score INTEGER,
            cluster INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# NLP-based risk classification
def classify_risk_type(text):
    """
    Classify risk type based on text content using keyword matching.
    Returns: 'Technical', 'Organizational', or 'External'
    """
    text = text.lower()
    
    technical_keywords = [
        'software', 'hardware', 'system', 'server', 'database', 'code', 'bug',
        'integration', 'api', 'network', 'infrastructure', 'technology',
        'platform', 'security', 'vulnerability', 'performance', 'scalability',
        'deployment', 'configuration', 'technical', 'architecture'
    ]
    
    organizational_keywords = [
        'team', 'staff', 'resource', 'budget', 'schedule', 'timeline',
        'management', 'communication', 'skill', 'training', 'experience',
        'organizational', 'process', 'workflow', 'coordination', 'leadership',
        'stakeholder', 'meeting', 'documentation', 'knowledge', 'turnover'
    ]
    
    external_keywords = [
        'vendor', 'supplier', 'third-party', 'market', 'competitor', 'regulatory',
        'compliance', 'legal', 'economic', 'political', 'external', 'customer',
        'client', 'partner', 'contract', 'license', 'weather', 'pandemic',
        'government', 'industry', 'environment'
    ]
    
    technical_score = sum(1 for keyword in technical_keywords if keyword in text)
    organizational_score = sum(1 for keyword in organizational_keywords if keyword in text)
    external_score = sum(1 for keyword in external_keywords if keyword in text)
    
    scores = {
        'Technical': technical_score,
        'Organizational': organizational_score,
        'External': external_score
    }
    
    max_score = max(scores.values())
    if max_score == 0:
        return 'Technical'  # Default
    
    return max(scores, key=scores.get)

# AI Clustering
def perform_clustering(risks_df):
    """
    Perform k-means clustering on risks based on text and numerical features.
    """
    if len(risks_df) < 3:
        risks_df['cluster'] = 0
        return risks_df
    
    # Combine text fields
    risks_df['combined_text'] = (
        risks_df['title'].fillna('') + ' ' + 
        risks_df['cause'].fillna('') + ' ' + 
        risks_df['consequence'].fillna('')
    )
    
    # TF-IDF vectorization
    vectorizer = TfidfVectorizer(max_features=50, stop_words='english')
    text_features = vectorizer.fit_transform(risks_df['combined_text']).toarray()
    
    # Numerical features
    numerical_features = risks_df[['likelihood', 'impact', 'risk_score']].values
    scaler = StandardScaler()
    numerical_features_scaled = scaler.fit_transform(numerical_features)
    
    # Combine features
    combined_features = np.hstack([text_features, numerical_features_scaled])
    
    # Determine optimal number of clusters (3-5)
    n_clusters = min(5, max(3, len(risks_df) // 3))
    
    # K-means clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    risks_df['cluster'] = kmeans.fit_predict(combined_features)
    
    return risks_df

# Database operations
def get_all_risks():
    conn = sqlite3.connect(DATABASE_PATH)
    df = pd.read_sql_query("SELECT * FROM risks ORDER BY risk_score DESC", conn)
    conn.close()
    return df

def add_risk(title, cause, consequence, likelihood, impact, risk_type=None):
    risk_score = likelihood * impact
    
    # Auto-classify if not provided
    if not risk_type:
        combined_text = f"{title} {cause} {consequence}"
        risk_type = classify_risk_type(combined_text)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO risks (title, cause, consequence, likelihood, impact, risk_type, risk_score)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (title, cause, consequence, likelihood, impact, risk_type, risk_score))
    conn.commit()
    conn.close()
    
    # Update clusters
    update_clusters()

def update_risk(risk_id, title, cause, consequence, likelihood, impact, risk_type):
    risk_score = likelihood * impact
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE risks 
        SET title=?, cause=?, consequence=?, likelihood=?, impact=?, risk_type=?, risk_score=?
        WHERE id=?
    ''', (title, cause, consequence, likelihood, impact, risk_type, risk_score, risk_id))
    conn.commit()
    conn.close()
    
    # Update clusters
    update_clusters()

def delete_risk(risk_id):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM risks WHERE id=?', (risk_id,))
    conn.commit()
    conn.close()
    
    # Update clusters
    update_clusters()

def update_clusters():
    """
    Recalculate clusters for all risks.
    """
    df = get_all_risks()
    if len(df) == 0:
        return
    
    df = perform_clustering(df)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    for _, row in df.iterrows():
        cursor.execute('UPDATE risks SET cluster=? WHERE id=?', (int(row['cluster']), int(row['id'])))
    conn.commit()
    conn.close()

# Visualization functions
def generate_heatmap():
    df = get_all_risks()
    
    # Create 5x5 matrix
    heatmap_data = np.zeros((5, 5))
    
    for _, row in df.iterrows():
        likelihood = int(row['likelihood']) - 1
        impact = int(row['impact']) - 1
        heatmap_data[4 - likelihood][impact] += 1  # Flip for proper display
    
    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data,
        x=['1', '2', '3', '4', '5'],
        y=['5', '4', '3', '2', '1'],
        colorscale=[
            [0, 'rgb(144, 238, 144)'],      # Light green
            [0.3, 'rgb(255, 255, 0)'],      # Yellow
            [0.6, 'rgb(255, 165, 0)'],      # Orange
            [1, 'rgb(255, 0, 0)']           # Red
        ],
        text=heatmap_data,
        texttemplate='%{text}',
        textfont={"size": 16},
        showscale=True,
        hovertemplate='Likelihood: %{y}<br>Impact: %{x}<br>Count: %{z}<extra></extra>'
    ))
    
    fig.update_layout(
        title='Risk Heatmap (Likelihood vs Impact)',
        xaxis_title='Impact',
        yaxis_title='Likelihood',
        width=600,
        height=500,
        font=dict(size=12)
    )
    
    return fig.to_json()

def generate_bar_chart():
    df = get_all_risks()
    
    if len(df) == 0:
        fig = go.Figure()
        fig.update_layout(title='Top 10 Risks by Score', xaxis_title='Risk Score', yaxis_title='Risk')
        return fig.to_json()
    
    top_risks = df.nlargest(10, 'risk_score')
    
    # Color based on risk level
    colors = []
    for score in top_risks['risk_score']:
        if score >= 15:
            colors.append('rgb(255, 0, 0)')      # Red
        elif score >= 6:
            colors.append('rgb(255, 165, 0)')    # Orange
        else:
            colors.append('rgb(144, 238, 144)')  # Green
    
    fig = go.Figure(data=[
        go.Bar(
            y=top_risks['title'],
            x=top_risks['risk_score'],
            orientation='h',
            marker=dict(color=colors),
            text=top_risks['risk_score'],
            textposition='auto',
            hovertemplate='<b>%{y}</b><br>Score: %{x}<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title='Top 10 Risks by Score',
        xaxis_title='Risk Score',
        yaxis_title='Risk',
        height=500,
        yaxis={'categoryorder': 'total ascending'}
    )
    
    return fig.to_json()

def generate_scatter_plot():
    df = get_all_risks()
    
    if len(df) == 0:
        fig = go.Figure()
        fig.update_layout(title='Risk Clusters', xaxis_title='Likelihood', yaxis_title='Impact')
        return fig.to_json()
    
    fig = px.scatter(
        df,
        x='likelihood',
        y='impact',
        color='cluster',
        size='risk_score',
        hover_data=['title', 'risk_type'],
        title='Risk Clusters (AI-Generated)',
        labels={'likelihood': 'Likelihood', 'impact': 'Impact', 'cluster': 'Cluster'},
        color_continuous_scale='Viridis'
    )
    
    fig.update_layout(
        width=700,
        height=500,
        xaxis=dict(range=[0.5, 5.5]),
        yaxis=dict(range=[0.5, 5.5])
    )
    
    return fig.to_json()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/risks', methods=['GET'])
def get_risks():
    df = get_all_risks()
    risks = df.to_dict('records')
    return jsonify(risks)

@app.route('/api/risks', methods=['POST'])
def create_risk():
    data = request.json
    add_risk(
        data['title'],
        data.get('cause', ''),
        data.get('consequence', ''),
        int(data['likelihood']),
        int(data['impact']),
        data.get('risk_type')
    )
    return jsonify({'status': 'success'})

@app.route('/api/risks/<int:risk_id>', methods=['PUT'])
def update_risk_route(risk_id):
    data = request.json
    update_risk(
        risk_id,
        data['title'],
        data.get('cause', ''),
        data.get('consequence', ''),
        int(data['likelihood']),
        int(data['impact']),
        data['risk_type']
    )
    return jsonify({'status': 'success'})

@app.route('/api/risks/<int:risk_id>', methods=['DELETE'])
def delete_risk_route(risk_id):
    delete_risk(risk_id)
    return jsonify({'status': 'success'})

@app.route('/api/classify', methods=['POST'])
def classify_risk():
    data = request.json
    text = f"{data.get('title', '')} {data.get('cause', '')} {data.get('consequence', '')}"
    risk_type = classify_risk_type(text)
    return jsonify({'risk_type': risk_type})

@app.route('/api/visualizations')
def get_visualizations():
    return jsonify({
        'heatmap': generate_heatmap(),
        'bar_chart': generate_bar_chart(),
        'scatter_plot': generate_scatter_plot()
    })

@app.route('/api/export/csv')
def export_csv():
    df = get_all_risks()
    export_path = os.path.join(EXPORT_FOLDER, f'risks_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
    df.to_csv(export_path, index=False)
    return send_file(export_path, as_attachment=True)

@app.route('/api/export/excel')
def export_excel():
    df = get_all_risks()
    export_path = os.path.join(EXPORT_FOLDER, f'risks_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx')
    df.to_excel(export_path, index=False, engine='openpyxl')
    return send_file(export_path, as_attachment=True)

@app.route('/api/import', methods=['POST'])
def import_data():
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': 'No file selected'}), 400
    
    # Save file
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    
    try:
        # Read file
        if file.filename.endswith('.csv'):
            df = pd.read_csv(filepath)
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(filepath)
        else:
            return jsonify({'status': 'error', 'message': 'Unsupported file format'}), 400
        
        # Import risks
        required_columns = ['title', 'likelihood', 'impact']
        if not all(col in df.columns for col in required_columns):
            return jsonify({'status': 'error', 'message': 'Missing required columns'}), 400
        
        for _, row in df.iterrows():
            add_risk(
                row['title'],
                row.get('cause', ''),
                row.get('consequence', ''),
                int(row['likelihood']),
                int(row['impact']),
                row.get('risk_type')
            )
        
        return jsonify({'status': 'success', 'message': f'Imported {len(df)} risks'})
    
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    init_db()
    print("\n" + "="*60)
    print("  AI-Assisted Risk Management Tool")
    print("  Starting server...")
    print("  Open your browser and navigate to: http://localhost:5000")
    print("="*60 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)