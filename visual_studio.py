"""Plain-language visual exploration for MATH 331, built around selectable variables."""
from __future__ import annotations
import io
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import streamlit as st

LABELS = {
    'student_id':'Student number', 'study_hours':'Study hours', 'attendance_pct':'Attendance (%)',
    'exam_score':'Examination score', 'major':'Field of study',
    'customer_id':'Customer number', 'newsletter':'Newsletter subscription', 'purchased':'Made a purchase',
    'region':'Region', 'amount_spent':'Amount spent ($)',
    'person_id':'Participant number','before_score':'Before score','after_score':'After score','group':'Group',
    'sample_number':'Measurement number','diameter_mm':'Diameter (mm)','shift':'Work shift',
    'day':'Day number','temperature_c':'Temperature (°C)','rain':'Rain recorded (1 = yes, 0 = no)',
    'wind_kmh':'Wind speed (km/h)','bike_trips':'Bicycle trips',
    'sepal_length_cm':'Sepal length (cm)','sepal_width_cm':'Sepal width (cm)',
    'petal_length_cm':'Petal length (cm)','petal_width_cm':'Petal width (cm)',
    'species':'Flower species','cultivar':'Wine variety','malic_acid':'Malic acid',
    'alcalinity_of_ash':'Ash alkalinity','total_phenols':'Total phenols',
    'nonflavanoid_phenols':'Nonflavonoid phenols','proanthocyanins':'Proanthocyanins',
    'color_intensity':'Color intensity','phenolic_ratio':'Phenolic ratio','disease_progression':'Disease progression score',
    'bmi':'Standardized body mass index','bp':'Standardized blood pressure',
    'age':'Standardized age','sex':'Standardized sex code','target':'Disease progression score',
    'sample_sd':'Sample standard deviation','sample_variance':'Sample variance',
    'small_simulated_SE':'Standard error for smaller samples','large_simulated_SE':'Standard error for larger samples',
    's1':'Standardized blood measure 1','s2':'Standardized blood measure 2',
    's3':'Standardized blood measure 3','s4':'Standardized blood measure 4',
    's5':'Standardized blood measure 5','s6':'Standardized blood measure 6',
}
IDENTIFIERS={'student_id','customer_id','person_id','sample_number','day'}
BINARY_NUMERIC={'rain'}


def nice(s):
    s=str(s)
    if s in LABELS:return LABELS[s]
    return s.replace('_',' ').replace('-', ' ').strip().capitalize()


def value_label(s):
    if isinstance(s,str):return s.replace('_',' ')
    return str(s)


def numeric_cols(df):
    return [c for c in df if pd.api.types.is_numeric_dtype(df[c]) and c not in IDENTIFIERS|BINARY_NUMERIC and df[c].notna().sum()>=3]


def category_cols(df):
    return [c for c in df if df[c].notna().sum()>0 and (
        not pd.api.types.is_numeric_dtype(df[c]) or c in BINARY_NUMERIC or (c not in IDENTIFIERS and df[c].nunique(dropna=True)<=7))
        and df[c].nunique(dropna=True)<=25]


def shown_df(frame):
    return frame.rename(columns={c:nice(c) for c in frame.columns})


def figure(ax_title,xlabel,ylabel):
    fig,ax=plt.subplots(figsize=(8.2,4.5),facecolor='white')
    ax.set_title(ax_title,fontsize=13)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y',alpha=.12)
    return fig,ax


def download_chart(fig, key, filename):
    fig.tight_layout()
    st.pyplot(fig,clear_figure=False,use_container_width=True)
    out=io.BytesIO();fig.savefig(out,format='png',dpi=200,facecolor='white',bbox_inches='tight')
    st.download_button('Download this figure (PNG)',out.getvalue(),mime='image/png',
        file_name=re.sub('[^A-Za-z0-9._-]+','_',filename)+'.png',key=key+'_download')
    plt.close(fig)
    return out.getvalue()


def dataset_overview(df, key, expanded=True):
    with st.expander('Explore the dataset and what its columns mean',expanded=expanded):
        st.write(f'**{len(df):,} rows (observations)** and **{len(df.columns)} columns (variables)**.')
        st.caption('Each row is one observation. A numerical variable measures an amount; a categorical variable identifies a group or category.')
        overview=[]
        ns=set(numeric_cols(df));cs=set(category_cols(df))
        for c in df:
            kind='Numerical measurement' if c in ns else 'Category' if c in cs else 'Identifier / other'
            overview.append({'Variable':nice(c),'Type':kind,'Missing values':int(df[c].isna().sum())})
        st.dataframe(pd.DataFrame(overview),hide_index=True,use_container_width=True)
        st.dataframe(shown_df(df.head(12)),hide_index=True,use_container_width=True)
        st.download_button('Download this dataset (CSV)',shown_df(df).to_csv(index=False).encode('utf-8'),
                mime='text/csv',file_name=f'MATH331_{key}_Data.csv',key=key+'_full_data')


def variable_summary(df,key='summary',max_variables=4):
    nums=numeric_cols(df)
    if not nums:
        st.info('This dataset has no measured numerical columns for a numerical summary.')
        return None
    default=[c for c in ('exam_score','study_hours','attendance_pct','sepal_length_cm','petal_length_cm','amount_spent','temperature_c') if c in nums][:2]
    selected=st.multiselect('Choose numerical variables to describe (one or several)',nums,default=default or nums[:min(2,len(nums))],
         max_selections=max_variables,format_func=nice,key=key+'_variables')
    if not selected:st.info('Choose at least one numerical variable.');return None
    rows=[]
    for c in selected:
        x=pd.to_numeric(df[c],errors='coerce').dropna()
        if len(x)<2:continue
        rows.append({'Variable':nice(c),'Number of observations':int(len(x)),
        'Mean':float(x.mean()),'Median':float(x.median()),'Sample standard deviation':float(x.std(ddof=1)),
        'Minimum':float(x.min()),'Maximum':float(x.max())})
    summary=pd.DataFrame(rows)
    if summary.empty:return None
    st.dataframe(summary.round(2),hide_index=True,use_container_width=True)
    st.caption('Mean = arithmetic average; median = middle value after sorting; sample standard deviation = spread of observations in their original units. Different variable units should not be compared directly.')
    st.download_button('Download descriptive statistics (CSV)',summary.to_csv(index=False).encode('utf-8'),
        mime='text/csv',file_name=f'MATH331_{key}_Descriptive_Statistics.csv',key=key+'_summary_download')
    return summary


def category_summary(df,key):
    cats=category_cols(df)
    if not cats:st.info('No short categorical column is available in this dataset.');return None
    col=st.selectbox('Choose the category you want to count',cats,format_func=nice,key=key+'_cat')
    ct=df[col].fillna('Missing').map(value_label).value_counts()
    table=pd.DataFrame({'Category':ct.index,'Count':ct.values,'Percent of observations':(100*ct/ct.sum()).round(1).values})
    st.dataframe(table,hide_index=True,use_container_width=True)
    st.caption(f'**{nice(col)}:** The count is the number of observations in each category. Percent is that number divided by all counted observations, multiplied by 100.')
    st.download_button('Download category counts (CSV)',table.to_csv(index=False).encode('utf-8'),mime='text/csv',file_name=f'MATH331_{key}_Category_Counts.csv',key=key+'_category_download')
    return col,ct


def interactive_chart(df,key,chart_types=None):
    nums=numeric_cols(df); cats=category_cols(df)
    possible=[]
    if nums:possible+=['Histogram','Boxplot']
    if cats:possible+=['Bar chart','Pie chart']
    if len(nums)>=2:possible+=['Scatterplot']
    if nums and cats:possible+=['Boxplots by category','Average by category']
    if chart_types is not None:possible=[v for v in possible if v in chart_types]
    if not possible:st.info('Choose a dataset containing the variables required for a graph.');return None
    chart=st.selectbox('Select the type of figure',possible,key=key+'_type')
    st.caption({
      'Histogram':'Shows how many numerical observations fall within each range.',
      'Boxplot':'Summarizes the median, middle 50% of values, and possible unusual values.',
      'Bar chart':'Compares how many observations belong to each category.',
      'Pie chart':'Shows the percentage share of categories in one whole (best with a few categories).',
      'Scatterplot':'Shows how two numerical variables change together. Each point is one observation.',
      'Boxplots by category':'Compares the spread of a numerical variable across different groups.',
      'Average by category':'Compares the sample means of a numerical variable across groups. A difference does not automatically imply statistical significance.'
    }[chart])
    def picknum(name, default=0):return st.selectbox(name,nums,index=min(default,len(nums)-1),format_func=nice,key=key+'_'+name.replace(' ','_'))
    def pickcat(name):return st.selectbox(name,cats,format_func=nice,key=key+'_'+name.replace(' ','_'))
    caption='';data=None
    if chart in ('Histogram','Boxplot'):
        col=picknum('Choose the numerical variable')
        data=pd.to_numeric(df[col],errors='coerce').dropna()
        fig,ax=figure(f'{chart}: {nice(col)}',nice(col),'Number of observations' if chart=='Histogram' else '')
        if chart=='Histogram':
            bins=st.slider('Number of bins (intervals)',5,30,12,key=key+'_bins')
            ax.hist(data,bins=bins,edgecolor='white')
            ax.axvline(data.mean(),label='Sample mean',linestyle='--');ax.legend()
            caption=f'{len(data)} observed values. The mean is {data.mean():.2f}. Tall bars show where many observations fall.'
        else:
            ax.boxplot([data.to_numpy()],labels=[nice(col)],showfliers=True)
            ax.set_ylabel(nice(col));ax.set_xlabel('')
            caption=f'The median is {data.median():.2f}; the middle half of values lies approximately between {data.quantile(.25):.2f} and {data.quantile(.75):.2f}. Points beyond the whiskers may be unusual.'
    elif chart in ('Bar chart','Pie chart'):
        col=pickcat('Choose the categorical variable')
        ct=df[col].fillna('Missing').map(value_label).value_counts()
        if len(ct)>10:st.warning('Many categories will be difficult to read. Consider another categorical variable.')
        fig,ax=figure(f'{chart}: {nice(col)}',nice(col),'Number of observations')
        if chart=='Bar chart':
            ax.bar(ct.index.astype(str),ct.values);ax.tick_params(axis='x',labelrotation=20)
        else:
            ax.clear();ax.pie(ct.values,labels=[str(x) for x in ct.index],autopct='%1.1f%%',startangle=90,
                textprops={'fontsize':10});ax.axis('equal');ax.set_title(f'Share by {nice(col)}')
        caption=f'There are {len(ct)} categories. The most common is {ct.index[0]} ({ct.iloc[0]} observations, {100*ct.iloc[0]/ct.sum():.1f}%).'
    elif chart=='Scatterplot':
        x=picknum('Choose horizontal variable')
        y_choices=[c for c in nums if c!=x]
        y=st.selectbox('Choose vertical variable',y_choices,format_func=nice,key=key+'_scatter_y')
        clean=df[[x,y]].apply(pd.to_numeric,errors='coerce').dropna()
        fig,ax=figure(f'{nice(y)} versus {nice(x)}',nice(x),nice(y))
        ax.scatter(clean[x],clean[y],alpha=.65,s=24)
        r=clean[x].corr(clean[y])
        caption=f'The sample Pearson correlation is {r:.2f} (when defined). A pattern can indicate association, not cause and effect.'
    else:
        cat=pickcat('Choose grouping category')
        num=picknum('Choose numerical measurement')
        clean=df[[cat,num]].dropna().copy()
        counts=clean[cat].value_counts(); valid=counts[counts>=2].index
        clean=clean[clean[cat].isin(valid)]
        grouped=clean.groupby(cat,observed=True)[num]
        if grouped.ngroups<1:st.warning('No category has enough observations for this graph.');return None
        names=[value_label(c) for c in grouped.groups]
        fig,ax=figure(f'{nice(num)} by {nice(cat)}',nice(cat),nice(num))
        if chart=='Boxplots by category':
            ax.boxplot([v.to_numpy() for _,v in grouped],labels=names,showfliers=True)
            caption='Compare each group’s median (central line), middle half of values (box), and possible unusual observations (points).'
        else:
            means=grouped.mean();ax.bar([value_label(c) for c in means.index],means.to_numpy())
            caption='Bars are the sample mean within each category. They summarize the observed groups, not proof of a population difference.'
        ax.tick_params(axis='x',labelrotation=15)
    raw=download_chart(fig,key+'_plot',f'MATH331_{key}_{chart.replace(" ", "_")}')
    if '_student' in key:
        st.caption('**Student task:** Read the axes, identify the relevant numerical features, and explain this graph in your own words. The app does not write the conclusion for you.')
    else:
        st.info('**How to read this figure:** '+caption)
    return raw


def grouped_statistics(df,key):
    nums=numeric_cols(df);cats=category_cols(df)
    if not nums or not cats:
        st.info('This dataset needs a category and a numerical measurement to compare groups.')
        return None
    c=st.selectbox('Choose the category for comparison',cats,format_func=nice,key=key+'_group')
    n=st.selectbox('Choose the numerical measurement to compare',nums,format_func=nice,key=key+'_measure')
    sub=df[[c,n]].dropna()
    summary=sub.groupby(c,observed=True)[n].agg(['count','mean','median','std','min','max']).reset_index()
    summary.columns=[nice(c),'Number of observations','Mean','Median','Sample standard deviation','Minimum','Maximum']
    st.dataframe(summary.round(2),hide_index=True,use_container_width=True)
    st.caption('Compare the mean and median within each group. The sample standard deviation describes within-group spread; it may be unavailable when only one observation is present. Differences in sample means do not by themselves establish cause or statistical significance.')
    st.download_button('Download comparison by category (CSV)',summary.to_csv(index=False).encode('utf-8'),
        mime='text/csv',file_name=f'MATH331_{key}_Group_Comparison.csv',key=key+'_group_download')
    return summary


def full_intro_lab(df,key):
    st.markdown('#### 1. Look at the observations and variables')
    dataset_overview(df,key,expanded=True)
    st.markdown('#### 2. Explore numerical measurements')
    variable_summary(df,key+'_summary')
    st.markdown('#### 3. Explore a categorical variable')
    category_summary(df,key+'_category')
    st.markdown('#### 4. Compare a numerical measurement across categories')
    grouped_statistics(df,key+'_groups')
    st.markdown('#### 5. Choose and interpret your figure')
    chart=interactive_chart(df,key+'_charts')
    st.markdown('#### 6. Compare different figures (optional additional classroom activity)')
    with st.expander('Try another graph and compare what it tells you',expanded=False):
        interactive_chart(df,key+'_more')
    st.markdown('#### 7. Explain what you learned')
    st.write('Use the statistics and chart above to describe one numerical measurement, one category, and any differences you notice. Explain what the charts show, and what they cannot prove.')
    return chart
