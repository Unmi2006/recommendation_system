import streamlit as st
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import json
import requests
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="PersonaAI - Recommendation Engine",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "# PersonaAI Recommendation System\nAdvanced personalization powered by AI"
    }
)

# ============================================================================
# CUSTOM STYLING & THEMING
# ============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=DM+Serif+Display&display=swap');
    
    :root {
        --primary-color: #00D9FF;
        --secondary-color: #FF006E;
        --accent-color: #8338EC;
        --dark-bg: #0a0e27;
        --card-bg: #1a1f3a;
        --text-primary: #ffffff;
        --text-secondary: #b0b8d4;
        --success: #06FFA5;
        --warning: #FFB800;
    }
    
    * {
        font-family: 'Space Grotesk', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0a0e27 0%, #16213e 100%);
        color: var(--text-primary);
    }
    
    .main {
        padding: 2rem;
    }
    
    /* Header Styling */
    .header-container {
        background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(255, 0, 110, 0.1) 100%);
        border: 1px solid rgba(0, 217, 255, 0.3);
        border-radius: 20px;
        padding: 2.5rem;
        margin-bottom: 2rem;
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px rgba(0, 217, 255, 0.1);
    }
    
    .header-title {
        font-family: 'DM Serif Display', serif;
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00D9FF 0%, #FF006E 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
    }
    
    .header-subtitle {
        font-size: 1.1rem;
        color: var(--text-secondary);
        font-weight: 400;
    }
    
    /* Card Styling */
    .metric-card {
        background: linear-gradient(135deg, #1a1f3a 0%, #2d2e47 100%);
        border: 1px solid rgba(0, 217, 255, 0.2);
        border-radius: 15px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        border-color: rgba(0, 217, 255, 0.5);
        box-shadow: 0 8px 32px rgba(0, 217, 255, 0.15);
        transform: translateY(-4px);
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 0.5rem;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00D9FF 0%, #8338EC 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Product Card */
    .product-card {
        background: linear-gradient(135deg, #1a1f3a 0%, #22264a 100%);
        border: 1px solid rgba(0, 217, 255, 0.15);
        border-radius: 15px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
        cursor: pointer;
    }
    
    .product-card:hover {
        border-color: #00D9FF;
        box-shadow: 0 12px 40px rgba(0, 217, 255, 0.2);
        transform: translateY(-8px);
    }
    
    .product-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 0.5rem;
    }
    
    .product-category {
        display: inline-block;
        background: rgba(0, 217, 255, 0.1);
        border: 1px solid rgba(0, 217, 255, 0.3);
        color: #00D9FF;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    .product-score {
        background: linear-gradient(135deg, #00D9FF 0%, #8338EC 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 1.5rem;
        font-weight: 700;
    }
    
    /* Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #00D9FF 0%, #8338EC 100%);
        color: #000;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 2rem;
        font-weight: 700;
        font-size: 1rem;
        transition: all 0.3s ease;
        cursor: pointer;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(0, 217, 255, 0.3);
    }
    
    /* Slider Styling */
    .stSlider > div > div > div {
        background: linear-gradient(135deg, #00D9FF 0%, #8338EC 100%);
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        background-color: rgba(0, 217, 255, 0.1);
        border: 1px solid rgba(0, 217, 255, 0.2);
        padding: 1rem 2rem;
        color: var(--text-secondary);
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: rgba(0, 217, 255, 0.2);
        border-color: #00D9FF;
        color: #00D9FF;
    }
    
    /* Sidebar */
    .sidebar .sidebar-content {
        background: linear-gradient(135deg, #1a1f3a 0%, #16213e 100%);
    }
    
    /* Input Fields */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > select,
    .stNumberInput > div > div > input {
        background-color: #16213e !important;
        border: 1px solid rgba(0, 217, 255, 0.2) !important;
        color: var(--text-primary) !important;
        border-radius: 10px !important;
    }
    
    /* Success Messages */
    .stSuccess {
        background-color: rgba(6, 255, 165, 0.1) !important;
        border: 1px solid #06FFA5 !important;
        border-radius: 10px !important;
    }
    
    /* Info Messages */
    .stInfo {
        background-color: rgba(0, 217, 255, 0.1) !important;
        border: 1px solid #00D9FF !important;
        border-radius: 10px !important;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: rgba(0, 217, 255, 0.1) !important;
        border: 1px solid rgba(0, 217, 255, 0.2) !important;
        border-radius: 10px !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# RECOMMENDATION SYSTEM CLASSES
# ============================================================================

class RecommendationEngine:
    """Advanced recommendation engine with multiple algorithms"""
    
    def __init__(self):
        self.users_df = None
        self.items_df = None
        self.interactions_df = None
        self.similarity_matrix = None
        
    def generate_sample_data(self):
        """Generate realistic sample data"""
        np.random.seed(42)
        
        # Movies/Products database
        items = {
            'item_id': range(1, 51),
            'title': self._generate_titles(),
            'category': np.random.choice(['Action', 'Drama', 'Comedy', 'Sci-Fi', 'Thriller'], 50),
            'genre': np.random.choice(['Adventure', 'Mystery', 'Romance', 'Horror', 'Animation'], 50),
            'rating': np.random.uniform(6.5, 9.5, 50),
            'release_year': np.random.randint(2018, 2024, 50),
            'popularity': np.random.uniform(0.1, 1.0, 50),
        }
        self.items_df = pd.DataFrame(items)
        
        # User profiles
        users = {
            'user_id': range(1, 101),
            'username': [f'User_{i}' for i in range(1, 101)],
            'join_date': [datetime.now() - timedelta(days=np.random.randint(1, 730)) for _ in range(100)],
            'preference_action': np.random.uniform(0, 1, 100),
            'preference_drama': np.random.uniform(0, 1, 100),
            'preference_comedy': np.random.uniform(0, 1, 100),
        }
        self.users_df = pd.DataFrame(users)
        
        # User-Item interactions
        interactions = []
        for user_id in range(1, 101):
            num_interactions = np.random.randint(5, 25)
            item_ids = np.random.choice(range(1, 51), num_interactions, replace=False)
            
            for item_id in item_ids:
                interactions.append({
                    'user_id': user_id,
                    'item_id': item_id,
                    'rating': np.random.uniform(3, 10),
                    'interaction_count': np.random.randint(1, 10),
                    'timestamp': datetime.now() - timedelta(days=np.random.randint(1, 365))
                })
        
        self.interactions_df = pd.DataFrame(interactions)
        
    def _generate_titles(self):
        """Generate realistic product/movie titles"""
        first_words = ['The', 'Beyond', 'Lost', 'Rise', 'Fall', 'Silent', 'Eternal', 'Quantum', 'Digital', 'Cosmic']
        second_words = ['Shadow', 'Dawn', 'Horizon', 'Realm', 'Code', 'Mind', 'City', 'World', 'Dream', 'Fire']
        third_words = ['Chronicles', 'Saga', 'Legacy', 'Rise', 'Protocol', 'Era', 'Quest', 'Path', 'Gateway', 'Prophecy']
        
        titles = []
        for _ in range(50):
            title = f"{np.random.choice(first_words)} {np.random.choice(second_words)} {np.random.choice(third_words)}"
            titles.append(title)
        return titles
    
    def collaborative_filtering(self, user_id: int, n_recommendations: int = 10) -> pd.DataFrame:
        """User-based collaborative filtering"""
        # Create user-item matrix
        user_item_matrix = self.interactions_df.pivot_table(
            index='user_id',
            columns='item_id',
            values='rating',
            fill_value=0
        )
        
        # Calculate similarity between users
        user_similarities = cosine_similarity(user_item_matrix)
        user_similarity_df = pd.DataFrame(
            user_similarities,
            index=user_item_matrix.index,
            columns=user_item_matrix.index
        )
        
        # Find similar users
        similar_users = user_similarity_df[user_id].sort_values(ascending=False)[1:11]
        
        # Get items rated by similar users but not by current user
        user_rated = set(self.interactions_df[self.interactions_df['user_id'] == user_id]['item_id'])
        
        recommendations = {}
        for sim_user, similarity_score in similar_users.items():
            sim_user_items = self.interactions_df[self.interactions_df['user_id'] == sim_user]
            for _, row in sim_user_items.iterrows():
                if row['item_id'] not in user_rated:
                    if row['item_id'] not in recommendations:
                        recommendations[row['item_id']] = 0
                    recommendations[row['item_id']] += row['rating'] * similarity_score
        
        # Sort and get top recommendations
        top_items = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[:n_recommendations]
        
        rec_df = self.items_df[self.items_df['item_id'].isin([item[0] for item in top_items])].copy()
        rec_df['score'] = rec_df['item_id'].map(dict(top_items))
        rec_df['score'] = (rec_df['score'] / rec_df['score'].max() * 100).round(2)
        rec_df = rec_df.sort_values('score', ascending=False)
        
        return rec_df
    
    def content_based_filtering(self, user_id: int, n_recommendations: int = 10) -> pd.DataFrame:
        """Content-based filtering using item features"""
        user_interactions = self.interactions_df[self.interactions_df['user_id'] == user_id]
        
        if len(user_interactions) == 0:
            return pd.DataFrame()
        
        liked_items = user_interactions['item_id'].values
        liked_items_df = self.items_df[self.items_df['item_id'].isin(liked_items)]
        
        # Calculate average preference profile
        user_profile = {
            'avg_rating': liked_items_df['rating'].mean(),
            'avg_popularity': liked_items_df['popularity'].mean(),
            'avg_year': liked_items_df['release_year'].mean(),
        }
        
        # Find similar items
        unrated_items = self.items_df[~self.items_df['item_id'].isin(liked_items)]
        
        similarities = []
        for _, item in unrated_items.iterrows():
            rating_diff = abs(item['rating'] - user_profile['avg_rating']) / 10
            pop_diff = abs(item['popularity'] - user_profile['avg_popularity'])
            year_diff = abs(item['release_year'] - user_profile['avg_year']) / 10
            
            similarity = 1 - (rating_diff + pop_diff + year_diff) / 3
            similarities.append(similarity)
        
        unrated_items['similarity_score'] = similarities
        recommendations = unrated_items.nlargest(n_recommendations, 'similarity_score').copy()
        recommendations['score'] = (recommendations['similarity_score'] * 100).round(2)
        
        return recommendations[['item_id', 'title', 'category', 'genre', 'rating', 'score']]
    
    def hybrid_recommendation(self, user_id: int, n_recommendations: int = 10, 
                            collab_weight: float = 0.6, content_weight: float = 0.4) -> pd.DataFrame:
        """Hybrid approach combining collaborative and content-based filtering"""
        collab_recs = self.collaborative_filtering(user_id, n_recommendations * 2)
        content_recs = self.content_based_filtering(user_id, n_recommendations * 2)
        
        # Normalize scores
        if len(collab_recs) > 0:
            collab_recs['collab_score'] = collab_recs['score'] / collab_recs['score'].max()
        else:
            collab_recs['collab_score'] = 0
            
        if len(content_recs) > 0:
            content_recs['content_score'] = content_recs['score'] / content_recs['score'].max()
        else:
            content_recs['content_score'] = 0
        
        # Merge recommendations
        all_items = set(collab_recs['item_id']) | set(content_recs['item_id'])
        
        hybrid_scores = {}
        for item_id in all_items:
            collab_score = collab_recs[collab_recs['item_id'] == item_id]['score'].values
            content_score = content_recs[content_recs['item_id'] == item_id]['score'].values
            
            collab_score = collab_score[0] if len(collab_score) > 0 else 0
            content_score = content_score[0] if len(content_score) > 0 else 0
            
            hybrid_scores[item_id] = (collab_score * collab_weight + content_score * content_weight)
        
        sorted_items = sorted(hybrid_scores.items(), key=lambda x: x[1], reverse=True)[:n_recommendations]
        
        final_recs = self.items_df[self.items_df['item_id'].isin([item[0] for item in sorted_items])].copy()
        final_recs['score'] = final_recs['item_id'].map(dict(sorted_items))
        final_recs = final_recs.sort_values('score', ascending=False)
        
        return final_recs
    
    def trending_items(self, n_items: int = 10) -> pd.DataFrame:
        """Get trending items based on recent interactions"""
        recent_interactions = self.interactions_df[
            self.interactions_df['timestamp'] > datetime.now() - timedelta(days=30)
        ]
        
        trending = recent_interactions.groupby('item_id').agg({
            'interaction_count': 'sum',
            'rating': 'mean'
        }).reset_index()
        
        trending = trending.merge(self.items_df, on='item_id')
        trending['trend_score'] = (trending['interaction_count'] * trending['rating'] / 10)
        trending = trending.nlargest(n_items, 'trend_score')
        trending['score'] = (trending['trend_score'] / trending['trend_score'].max() * 100).round(2)
        
        return trending[['item_id', 'title', 'category', 'genre', 'rating', 'score']]


class PersonalizationAnalyzer:
    """Analyze user behavior and preferences"""
    
    def __init__(self, engine: RecommendationEngine):
        self.engine = engine
    
    def get_user_profile(self, user_id: int) -> Dict:
        """Generate detailed user profile"""
        user_interactions = self.engine.interactions_df[self.engine.interactions_df['user_id'] == user_id]
        
        if len(user_interactions) == 0:
            return {}
        
        interacted_items = self.engine.items_df[
            self.engine.items_df['item_id'].isin(user_interactions['item_id'])
        ]
        
        profile = {
            'total_interactions': len(user_interactions),
            'avg_rating': user_interactions['rating'].mean(),
            'favorite_category': interacted_items['category'].mode()[0] if len(interacted_items) > 0 else 'N/A',
            'favorite_genre': interacted_items['genre'].mode()[0] if len(interacted_items) > 0 else 'N/A',
            'avg_item_rating': interacted_items['rating'].mean() if len(interacted_items) > 0 else 0,
            'activity_level': 'High' if len(user_interactions) > 15 else 'Medium' if len(user_interactions) > 8 else 'Low',
            'items_reviewed': len(user_interactions),
        }
        
        return profile
    
    def get_category_preferences(self, user_id: int) -> pd.DataFrame:
        """Get user's preference distribution across categories"""
        user_interactions = self.engine.interactions_df[self.engine.interactions_df['user_id'] == user_id]
        interacted_items = self.engine.items_df[
            self.engine.items_df['item_id'].isin(user_interactions['item_id'])
        ]
        
        preferences = interacted_items['category'].value_counts().reset_index()
        preferences.columns = ['category', 'count']
        preferences['percentage'] = (preferences['count'] / preferences['count'].sum() * 100).round(1)
        
        return preferences


# ============================================================================
# INITIALIZATION & STATE MANAGEMENT
# ============================================================================

@st.cache_resource
def init_recommendation_engine():
    """Initialize recommendation engine with sample data"""
    engine = RecommendationEngine()
    engine.generate_sample_data()
    return engine

def initialize_session_state():
    """Initialize session state variables"""
    if 'engine' not in st.session_state:
        st.session_state.engine = init_recommendation_engine()
    
    if 'selected_user' not in st.session_state:
        st.session_state.selected_user = 1
    
    if 'selected_algo' not in st.session_state:
        st.session_state.selected_algo = 'Hybrid'
    
    if 'favorites' not in st.session_state:
        st.session_state.favorites = []
    
    if 'recommendation_history' not in st.session_state:
        st.session_state.recommendation_history = []

initialize_session_state()

# ============================================================================
# VISUALIZATION FUNCTIONS
# ============================================================================

def create_stats_visualizations(engine: RecommendationEngine):
    """Create summary statistics visualizations"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">Total Items</div>
            <div class="metric-value">50</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">Active Users</div>
            <div class="metric-value">100</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">Total Interactions</div>
            <div class="metric-value">""" + str(len(engine.interactions_df)) + """</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        avg_rating = engine.items_df['rating'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Avg Rating</div>
            <div class="metric-value">{avg_rating:.1f}★</div>
        </div>
        """, unsafe_allow_html=True)

def plot_category_distribution(engine: RecommendationEngine):
    """Plot category distribution"""
    category_counts = engine.items_df['category'].value_counts()
    
    fig = go.Figure(data=[
        go.Bar(
            x=category_counts.index,
            y=category_counts.values,
            marker=dict(
                color=category_counts.values,
                colorscale='Viridis',
                line=dict(color='rgba(0, 217, 255, 0.5)', width=2)
            ),
            text=category_counts.values,
            textposition='auto',
            hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title='<b>Items by Category</b>',
        xaxis_title='Category',
        yaxis_title='Count',
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#ffffff', family='Space Grotesk'),
        hovermode='x unified',
        showlegend=False,
    )
    
    return fig

def plot_rating_distribution(engine: RecommendationEngine):
    """Plot rating distribution"""
    fig = px.histogram(
        engine.items_df,
        x='rating',
        nbins=15,
        title='<b>Rating Distribution</b>',
        color_discrete_sequence=['#00D9FF'],
    )
    
    fig.update_traces(
        marker=dict(line=dict(color='rgba(0, 217, 255, 0.5)', width=2)),
        hovertemplate='<b>Rating Range: %{x}</b><br>Count: %{y}<extra></extra>'
    )
    
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#ffffff', family='Space Grotesk'),
        showlegend=False,
        xaxis_title='Rating',
        yaxis_title='Frequency'
    )
    
    return fig

def plot_user_preferences(analyzer: PersonalizationAnalyzer, user_id: int):
    """Plot user's category preferences"""
    preferences = analyzer.get_category_preferences(user_id)
    
    if len(preferences) == 0:
        st.info("No preference data available for this user.")
        return
    
    fig = go.Figure(data=[
        go.Pie(
            labels=preferences['category'],
            values=preferences['count'],
            hole=.3,
            marker=dict(
                line=dict(color='#0a0e27', width=2),
                colors=['#00D9FF', '#FF006E', '#8338EC', '#06FFA5', '#FFB800']
            ),
            textinfo='label+percent',
            hovertemplate='<b>%{label}</b><br>Items: %{value}<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title='<b>Category Preferences</b>',
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#ffffff', family='Space Grotesk'),
        showlegend=True,
    )
    
    return fig

def plot_recommendations_comparison(recs_dict: Dict[str, pd.DataFrame]):
    """Compare recommendations from different algorithms"""
    items_appeared = {}
    
    for algo, recs in recs_dict.items():
        for _, row in recs.head(10).iterrows():
            item_id = row['item_id']
            if item_id not in items_appeared:
                items_appeared[item_id] = {}
            items_appeared[item_id][algo] = row['score']
    
    # Take top 8 items
    top_items = sorted(
        items_appeared.items(),
        key=lambda x: max(x[1].values()),
        reverse=True
    )[:8]
    
    trace_data = {}
    for item_id, algo_scores in top_items:
        for algo in recs_dict.keys():
            if algo not in trace_data:
                trace_data[algo] = []
            trace_data[algo].append(algo_scores.get(algo, 0))
    
    fig = go.Figure()
    colors = ['#00D9FF', '#FF006E', '#8338EC']
    
    for i, (algo, scores) in enumerate(trace_data.items()):
        fig.add_trace(go.Bar(
            x=[f"Item {iid}" for iid, _ in top_items],
            y=scores,
            name=algo,
            marker_color=colors[i % len(colors)],
            hovertemplate='<b>%{x}</b><br>Score: %{y:.1f}<extra></extra>'
        ))
    
    fig.update_layout(
        title='<b>Algorithm Comparison</b>',
        xaxis_title='Items',
        yaxis_title='Recommendation Score',
        barmode='group',
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#ffffff', family='Space Grotesk'),
        hovermode='x unified'
    )
    
    return fig

def render_recommendation_cards(recommendations: pd.DataFrame, algo_name: str):
    """Render recommendation cards with beautiful styling"""
    if len(recommendations) == 0:
        st.warning(f"No recommendations available from {algo_name} algorithm.")
        return
    
    st.subheader(f"🎯 {algo_name} Recommendations")
    
    for idx, (_, rec) in enumerate(recommendations.head(10).iterrows(), 1):
        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
        
        with col1:
            st.markdown(f"""
            <div class="product-card">
                <div class="product-title">#{idx} • {rec['title']}</div>
                <div style="display: flex; gap: 0.5rem; margin-bottom: 1rem;">
                    <span class="product-category">{rec['category']}</span>
                    <span class="product-category">{rec['genre']}</span>
                </div>
                <div style="color: #b0b8d4; font-size: 0.9rem;">
                    Rating: <span style="color: #FFB800;">{'★' * int(rec['rating'] / 2)}</span> {rec['rating']:.1f}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            score = rec['score']
            st.markdown(f"""
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem; font-weight: 700; background: linear-gradient(135deg, #00D9FF 0%, #8338EC 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">
                    {score:.0f}%
                </div>
                <div style="color: #b0b8d4; font-size: 0.8rem; margin-top: 0.5rem;">Match Score</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            if st.button("❤️", key=f"fav_{algo_name}_{rec['item_id']}", help="Add to favorites"):
                if rec['item_id'] not in st.session_state.favorites:
                    st.session_state.favorites.append(rec['item_id'])
                    st.success("Added to favorites!")
        
        with col4:
            st.button("→", key=f"details_{algo_name}_{rec['item_id']}", help="View details")

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    # Header
    st.markdown("""
    <div class="header-container">
        <div class="header-title">✨ PersonaAI</div>
        <div class="header-subtitle">Intelligent Recommendation Engine - Powered by Advanced ML</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎯 Recommendations",
        "📊 Analytics",
        "👤 User Profile",
        "🔬 Algorithm Details",
        "⚙️ Settings"
    ])
    
    engine = st.session_state.engine
    analyzer = PersonalizationAnalyzer(engine)
    
    # ========================================================================
    # TAB 1: RECOMMENDATIONS
    # ========================================================================
    with tab1:
        col1, col2 = st.columns([1, 2], gap="large")
        
        with col1:
            st.subheader("Configure Recommendations")
            
            # User selection
            selected_user = st.selectbox(
                "Select User",
                options=engine.users_df['user_id'].values,
                format_func=lambda x: f"User {x}",
                key="user_selector"
            )
            st.session_state.selected_user = selected_user
            
            st.divider()
            
            # Algorithm selection
            st.write("**Select Algorithm**")
            algo_options = ["Collaborative Filtering", "Content-Based", "Hybrid", "Trending"]
            selected_algos = st.multiselect(
                "Choose one or more algorithms:",
                algo_options,
                default=["Hybrid"],
                label_visibility="collapsed"
            )
            
            st.divider()
            
            # Number of recommendations
            n_recs = st.slider(
                "Number of Recommendations",
                min_value=3,
                max_value=20,
                value=10,
                step=1
            )
            
            # Advanced settings
            with st.expander("⚙️ Advanced Settings"):
                collab_weight = st.slider(
                    "Collaborative Weight (Hybrid)",
                    min_value=0.0,
                    max_value=1.0,
                    value=0.6,
                    step=0.1
                )
                content_weight = 1.0 - collab_weight
                
                freshness_weight = st.slider(
                    "Content Freshness Weight",
                    min_value=0.0,
                    max_value=1.0,
                    value=0.3,
                    step=0.1
                )
            
            if st.button("🚀 Generate Recommendations", use_container_width=True):
                st.session_state.show_recs = True
            
        with col2:
            if st.session_state.get('show_recs', False):
                recommendations_dict = {}
                
                for algo in selected_algos:
                    with st.spinner(f"Generating {algo} recommendations..."):
                        if algo == "Collaborative Filtering":
                            recommendations_dict[algo] = engine.collaborative_filtering(
                                selected_user, n_recs
                            )
                        elif algo == "Content-Based":
                            recommendations_dict[algo] = engine.content_based_filtering(
                                selected_user, n_recs
                            )
                        elif algo == "Hybrid":
                            recommendations_dict[algo] = engine.hybrid_recommendation(
                                selected_user, n_recs, collab_weight
                            )
                        elif algo == "Trending":
                            recommendations_dict[algo] = engine.trending_items(n_recs)
                
                # Render recommendations
                for algo, recs in recommendations_dict.items():
                    render_recommendation_cards(recs, algo)
                    st.divider()
                
                # Comparison chart
                if len(recommendations_dict) > 1:
                    st.subheader("📈 Algorithm Comparison")
                    comparison_fig = plot_recommendations_comparison(recommendations_dict)
                    st.plotly_chart(comparison_fig, use_container_width=True)
                
                # Save to history
                st.session_state.recommendation_history.append({
                    'timestamp': datetime.now(),
                    'user_id': selected_user,
                    'algorithms': selected_algos,
                    'count': n_recs
                })
            else:
                st.info("👈 Select options and click 'Generate Recommendations' to get started")
    
    # ========================================================================
    # TAB 2: ANALYTICS
    # ========================================================================
    with tab2:
        st.subheader("System Analytics & Insights")
        
        # Statistics
        create_stats_visualizations(engine)
        
        st.divider()
        
        col1, col2 = st.columns(2, gap="large")
        
        with col1:
            st.plotly_chart(plot_category_distribution(engine), use_container_width=True)
        
        with col2:
            st.plotly_chart(plot_rating_distribution(engine), use_container_width=True)
        
        # User interaction heatmap
        st.subheader("User Interaction Insights")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            most_rated_item = engine.interactions_df.groupby('item_id')['interaction_count'].sum().idxmax()
            most_rated_title = engine.items_df[engine.items_df['item_id'] == most_rated_item]['title'].values[0]
            st.metric("Most Popular Item", most_rated_title, "👑")
        
        with col2:
            avg_interactions = engine.interactions_df.groupby('user_id').size().mean()
            st.metric("Avg Items Per User", f"{avg_interactions:.1f}", "📊")
        
        with col3:
            highly_rated = len(engine.items_df[engine.items_df['rating'] >= 8.5])
            st.metric("Premium Items (8.5+★)", highly_rated, "⭐")
    
    # ========================================================================
    # TAB 3: USER PROFILE
    # ========================================================================
    with tab3:
        st.subheader("User Profile & Behavior Analysis")
        
        selected_profile_user = st.selectbox(
            "Select User to Analyze",
            options=engine.users_df['user_id'].values,
            format_func=lambda x: f"User {x}",
            key="profile_user_selector"
        )
        
        profile = analyzer.get_user_profile(selected_profile_user)
        
        if profile:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Items Reviewed</div>
                    <div class="metric-value">{profile['items_reviewed']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Avg Rating</div>
                    <div class="metric-value">{profile['avg_rating']:.1f}★</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Favorite Category</div>
                    <div class="metric-value">{profile['favorite_category']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Activity Level</div>
                    <div class="metric-value">{profile['activity_level']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.divider()
            
            col1, col2 = st.columns(2, gap="large")
            
            with col1:
                st.plotly_chart(
                    plot_user_preferences(analyzer, selected_profile_user),
                    use_container_width=True
                )
            
            with col2:
                st.write("**User Summary**")
                user_data = engine.users_df[engine.users_df['user_id'] == selected_profile_user].iloc[0]
                st.write(f"**Username:** {user_data['username']}")
                st.write(f"**Member Since:** {user_data['join_date'].strftime('%B %d, %Y')}")
                st.write(f"**Favorite Genre:** {profile['favorite_genre']}")
                st.write(f"**Engagement:** {profile['activity_level']}")
                
                # Show user's rated items
                st.subheader("Recently Reviewed Items")
                user_interactions = engine.interactions_df[
                    engine.interactions_df['user_id'] == selected_profile_user
                ].sort_values('timestamp', ascending=False).head(5)
                
                if len(user_interactions) > 0:
                    for _, interaction in user_interactions.iterrows():
                        item = engine.items_df[engine.items_df['item_id'] == interaction['item_id']].iloc[0]
                        st.write(f"• **{item['title']}** - Rating: {'★' * int(interaction['rating'] / 2)} {interaction['rating']:.1f}")
                else:
                    st.info("No reviewed items yet")
        else:
            st.warning("No profile data available for this user.")
    
    # ========================================================================
    # TAB 4: ALGORITHM DETAILS
    # ========================================================================
    with tab4:
        st.subheader("Recommendation Algorithms Explained")
        
        col1, col2 = st.columns([1, 2], gap="large")
        
        with col1:
            algo_selected = st.radio(
                "Algorithm",
                ["Collaborative Filtering", "Content-Based", "Hybrid", "Trending"]
            )
        
        with col2:
            if algo_selected == "Collaborative Filtering":
                st.write("### Collaborative Filtering")
                st.write("""
                **How it works:**
                - Finds users with similar rating patterns
                - Recommends items liked by similar users
                - Based on the "wisdom of crowds" principle
                
                **Advantages:**
                - ✅ Discovers new items in the same taste community
                - ✅ No need for detailed item descriptions
                - ✅ Learns from implicit feedback
                
                **Disadvantages:**
                - ❌ Cold start problem (new users/items)
                - ❌ Sparse data issues
                - ❌ Popular items tend to dominate
                
                **Best for:** Items with rich interaction history
                """)
                
                with st.expander("📊 Mathematical Details"):
                    st.write("""
                    ```
                    User Similarity = Cosine Similarity(User A ratings, User B ratings)
                    
                    Recommendation Score = Σ(Similar Users' Ratings × Similarity Score)
                    ```
                    """)
            
            elif algo_selected == "Content-Based":
                st.write("### Content-Based Filtering")
                st.write("""
                **How it works:**
                - Analyzes features of items users liked
                - Finds similar items with matching characteristics
                - Uses item metadata for recommendations
                
                **Advantages:**
                - ✅ Works well for new items (no history needed)
                - ✅ Can explain recommendations
                - ✅ No cold start for items
                
                **Disadvantages:**
                - ❌ Requires good item descriptions
                - ❌ Limited discovery (stays in same category)
                - ❌ Difficult for subjective preferences
                
                **Best for:** Items with rich metadata
                """)
                
                with st.expander("📊 Mathematical Details"):
                    st.write("""
                    ```
                    Item Similarity = Distance(Item A features, Item B features)
                    
                    User Profile = Average(Features of liked items)
                    
                    Recommendation Score = Σ(Item Similarity × User Interest)
                    ```
                    """)
            
            elif algo_selected == "Hybrid":
                st.write("### Hybrid Approach")
                st.write("""
                **How it works:**
                - Combines Collaborative & Content-Based methods
                - Takes best of both approaches
                - Weights each algorithm's contribution
                
                **Advantages:**
                - ✅ Mitigates cold start problems
                - ✅ Balances serendipity and relevance
                - ✅ More robust recommendations
                - ✅ Adaptable to different scenarios
                
                **Disadvantages:**
                - ❌ More complex implementation
                - ❌ Higher computational cost
                - ❌ Requires tuning weights
                
                **Best for:** Production recommenders
                """)
                
                with st.expander("📊 Mathematical Details"):
                    st.write("""
                    ```
                    Hybrid Score = (α × Collab Score) + (β × Content Score)
                    
                    where α + β = 1 (normalized weights)
                    
                    α typically ranges from 0.4 to 0.7
                    ```
                    """)
            
            elif algo_selected == "Trending":
                st.write("### Trending & Popularity")
                st.write("""
                **How it works:**
                - Ranks items by recent popularity
                - Measures interaction velocity & ratings
                - Time-weighted scoring
                
                **Advantages:**
                - ✅ Fresh, timely recommendations
                - ✅ Great for discovery features
                - ✅ Easy to implement
                - ✅ Reduces diversity of very old content
                
                **Disadvantages:**
                - ❌ Not personalized
                - ❌ Bias toward mainstream items
                - ❌ Misses niche interests
                
                **Best for:** Explore/Discover pages
                """)
                
                with st.expander("📊 Mathematical Details"):
                    st.write("""
                    ```
                    Trend Score = (Interaction Count × Avg Rating) / Time Decay
                    
                    Time Decay = e^(-λ × days_since_interaction)
                    ```
                    """)
    
    # ========================================================================
    # TAB 5: SETTINGS
    # ========================================================================
    with tab5:
        st.subheader("System Settings & Configuration")
        
        col1, col2 = st.columns(2, gap="large")
        
        with col1:
            st.write("### Display Preferences")
            items_per_page = st.slider(
                "Items per page",
                min_value=5,
                max_value=20,
                value=10
            )
            
            theme = st.selectbox(
                "Theme",
                ["Dark Mode", "Light Mode"]
            )
            
            language = st.selectbox(
                "Language",
                ["English", "Spanish", "French", "German"]
            )
        
        with col2:
            st.write("### Algorithm Configuration")
            enable_cf = st.checkbox("Enable Collaborative Filtering", value=True)
            enable_cb = st.checkbox("Enable Content-Based", value=True)
            enable_trending = st.checkbox("Enable Trending", value=True)
            
            min_sim_threshold = st.slider(
                "Minimum Similarity Threshold",
                min_value=0.0,
                max_value=1.0,
                value=0.3,
                step=0.05
            )
        
        st.divider()
        
        st.write("### Recommendation History")
        if st.session_state.recommendation_history:
            history_df = pd.DataFrame(st.session_state.recommendation_history)
            st.dataframe(
                history_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No recommendation history yet")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Export Settings", use_container_width=True):
                settings = {
                    'items_per_page': items_per_page,
                    'theme': theme,
                    'language': language,
                    'min_sim_threshold': min_sim_threshold,
                }
                st.json(settings)
        
        with col2:
            if st.button("🔄 Reset to Defaults", use_container_width=True):
                st.success("Settings reset to defaults!")
        
        with col3:
            if st.button("💾 Save Settings", use_container_width=True):
                st.success("Settings saved successfully!")
    
    # Footer
    st.divider()
    st.markdown("""
    <div style="text-align: center; color: #b0b8d4; padding: 2rem; font-size: 0.9rem;">
        <p>✨ <b>PersonaAI</b> - Advanced Recommendation Engine</p>
        <p>Built with Streamlit | Powered by ML & AI</p>
        <p style="margin-top: 1rem; font-size: 0.8rem;">
            © 2024 PersonaAI. All rights reserved. | 
            <a href="#" style="color: #00D9FF;">Privacy Policy</a> | 
            <a href="#" style="color: #00D9FF;">Terms of Service</a>
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
