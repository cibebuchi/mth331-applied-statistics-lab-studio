"""Short editable classroom problems for data-led weeks: 1, 2, 12 and 13."""
from __future__ import annotations
import io
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import streamlit as st
from scipy import stats
from visual_studio import nice,numeric_cols,category_cols
import stats_engine as eng


def practice(week,track,frame,key):
    demo=track=='demo'; st.markdown('### Try Another Question')
    st.caption('Try the example, change the numbers, and compare your results.' if demo else 'Calculate your answers, then write your own explanation.')
    if week==1:
        st.markdown('**Question 1. Is this variable a category or a number?**')
        col=st.selectbox('Choose a dataset variable',list(frame.columns),format_func=nice,key=key+'_practice_var')
        kind='Numerical measurement' if col in numeric_cols(frame) else 'Categorical variable' if col in category_cols(frame) else 'Identifier or other variable'
        st.metric('Variable classification',kind)
        if demo:st.success('A numerical measurement is a quantity such as a score. A category identifies a group such as field of study. An identifier labels one row and is not a continuous measurement.')
        else:st.text_area('Explain WHY this variable has its classification.',key=key+'_practice_explain')
        st.markdown('**Question 2. Choose a chart for another variable.**')
        st.write('Open the figure selector above. Compare a bar chart with a pie chart for categories, or a histogram with a boxplot for measurements.')
        st.markdown('**Question 3. Compare examination scores across groups.**')
        st.write('Use the comparison table above, select a measurement and category, and identify the group with the largest sample mean.')
    elif week==2:
        st.markdown('**Question 1. Find the average and standard deviation of five examination scores.**')
        raw=st.text_input('Enter examination scores, separated by commas',
            '4, 6, 8, 10, 12' if demo else '5, 7, 9, 11, 13',key=key+'_practice_values')
        try:
            x=np.asarray([float(item.strip()) for item in raw.split(',') if item.strip()],dtype=float)
        except ValueError:
            st.warning('Enter numbers separated by commas, such as 4, 6, 8.');return
        if len(x)<3 or not np.isfinite(x).all():
            st.warning('Enter at least three valid scores.');return
        mean=float(x.mean());median=float(np.median(x));sd=float(x.std(ddof=1))
        left,middle,right=st.columns(3)
        with left:st.metric('Average score',f'{mean:.2f}')
        with middle:st.metric('Median score',f'{median:.2f}')
        with right:st.metric('Standard deviation',f'{sd:.2f}')
        with st.expander('How are these numbers calculated?',expanded=False):
            st.latex(r'\bar{x}=\frac{\sum x_i}{n}')
            st.latex(r's=\sqrt{\frac{\sum (x_i-\bar{x})^2}{n-1}}')
            st.write('**xᵢ:** one score. **n:** number of scores. **x̄:** average score. **s:** sample standard deviation.')
            st.write('Add all scores and divide by how many there are to find the mean. The standard deviation describes how much the scores vary.')
        if demo:
            st.success(f'The average is {mean:.2f} points. The standard deviation is {sd:.2f} points, which describes how much the scores vary.')
        else:
            st.text_area('Explain the average and standard deviation in your own words.',key=key+'_practice_mean')
    
        st.markdown('**Question 2. Compare examination scores for two classes.**')
        st.write('These are two made-up groups of five examination scores. Compare their averages and how much the scores vary.')
        first_default='60, 65, 70, 75, 80' if demo else '55, 60, 65, 70, 75'
        second_default='50, 60, 70, 80, 90' if demo else '45, 55, 65, 75, 85'
        left,right=st.columns(2)
        with left:raw_a=st.text_input('Class A scores',first_default,key=key+'_comparison_a')
        with right:raw_b=st.text_input('Class B scores',second_default,key=key+'_comparison_b')
        try:
            a_values=np.asarray([float(item.strip()) for item in raw_a.split(',') if item.strip()],dtype=float)
            b_values=np.asarray([float(item.strip()) for item in raw_b.split(',') if item.strip()],dtype=float)
        except ValueError:
            st.warning('Enter scores as numbers separated by commas.');return
        if min(len(a_values),len(b_values))<3 or not np.isfinite(a_values).all() or not np.isfinite(b_values).all():
            st.warning('Enter at least three valid scores in each class.');return
        summary=pd.DataFrame({
            'Class':['Class A','Class B'],
            'Average score':[float(a_values.mean()),float(b_values.mean())],
            'Standard deviation':[float(a_values.std(ddof=1)),float(b_values.std(ddof=1))],
            'Lowest score':[float(a_values.min()),float(b_values.min())],
            'Highest score':[float(a_values.max()),float(b_values.max())],
        })
        st.dataframe(summary.round(2),use_container_width=True,hide_index=True)
        fig,ax=plt.subplots(figsize=(7,3.5))
        ax.boxplot([a_values,b_values],showmeans=True,
                   meanprops={'marker':'o','markerfacecolor':'white','markeredgecolor':'black'})
        ax.set_xticks([1,2],['Class A','Class B'])
        ax.set(ylabel='Examination score (points)',xlabel='Class',title='Compare examination scores')
        ax.spines['top'].set_visible(False);ax.spines['right'].set_visible(False)
        fig.tight_layout();st.pyplot(fig)
        buf=io.BytesIO();fig.savefig(buf,format='png',dpi=180,bbox_inches='tight');plt.close(fig)
        st.download_button('Download comparison chart',buf.getvalue(),mime='image/png',
            file_name=f'MATH331_Week2_Compare_Classes_{track}.png',key=key+'_comparison_download')
        sd_a=float(a_values.std(ddof=1));sd_b=float(b_values.std(ddof=1))
        if demo:
            same='The classes have the same average. ' if np.isclose(a_values.mean(),b_values.mean()) else 'The classes have different averages. '
            more='Class A scores vary less.' if sd_a<sd_b else 'Class B scores vary less.' if sd_b<sd_a else 'Both classes have the same standard deviation.'
            st.success(f'{same}{more} A smaller standard deviation means the scores are more similar to one another.')
        else:
            st.text_area('Which class has more similar scores? Explain using its standard deviation and the chart.',
                         key=key+'_practice_spread')
    elif week==12:
        st.markdown('**Question 2. Are these two measurements related?**')
        num=numeric_cols(frame)
        if len(num)<2:return
        x=st.selectbox('Horizontal measurement',num,index=0,format_func=nice,key=key+'_otherx')
        y=st.selectbox('Vertical measurement',[c for c in num if c!=x],format_func=nice,key=key+'_othery')
        paired=frame[[x,y]].dropna();r,p=stats.pearsonr(paired[x],paired[y])
        st.metric('Pearson correlation',f'{r:.3f}')
        st.caption('r is between −1 and +1, indicating direction and strength of a LINEAR association. It does not establish causality.')
        fig,ax=plt.subplots(figsize=(7,3.5));ax.scatter(paired[x],paired[y],alpha=.55);ax.set(xlabel=nice(x),ylabel=nice(y),title='Practice: another numerical-variable pair')
        fig.tight_layout();st.pyplot(fig);buf=io.BytesIO();fig.savefig(buf,format='png',dpi=180,bbox_inches='tight');plt.close(fig)
        st.download_button('Download comparison figure',buf.getvalue(),mime='image/png',file_name=f'MATH331_Week12_Practice_{track}.png',key=key+'_practice_chart_download')
        if demo:st.success('Look at the upward or downward direction, the tightness of the points, and unusual observations. Then describe the sample correlation, and avoid causal claims.')
        else:st.text_area('Explain the graph and r-value in your own words.',key=key+'_practice_corr')
        st.markdown('**Question 3. Choose another pair of variables. Does the relationship change?**')
        st.write('Repeat the calculation with different measurements. Compare the new r-value and its scatterplot.')
    elif week==13:
        st.markdown('**Question 2. Does adding a second predictor change the model fit?**')
        numeric=numeric_cols(frame)
        if len(numeric)<3:return
        outcome=st.selectbox('Numerical response',numeric,index=0,format_func=nice,key=key+'_outcome')
        choices=[c for c in numeric if c!=outcome]
        first=st.selectbox('First predictor',choices,index=0,format_func=nice,key=key+'_first')
        second=st.selectbox('Add a second predictor',[c for c in choices if c!=first],index=0,format_func=nice,key=key+'_second')
        try:
            _,_,_,one=eng.regression(frame,outcome,[first]);_,_,_,two=eng.regression(frame,outcome,[first,second])
        except ValueError as exc:st.warning(str(exc));return
        a,b=st.columns(2)
        with a:st.metric('One predictor: R-squared',f'{one["R-squared"]:.3f}')
        with b:st.metric('Two predictors: R-squared',f'{two["R-squared"]:.3f}')
        st.caption('R-squared describes the proportion of response variability explained IN THIS DATASET. Adding predictors cannot reduce in-sample R-squared.')
        if demo:st.success('Compare the coefficients and residual plots, not only R-squared. A higher in-sample R-squared may reflect extra model complexity and does not prove better future prediction.')
        else:st.text_area('Explain the difference and one limitation of in-sample model fit.',key=key+'_practice_r2')
        st.markdown('**Question 3. What does the slope mean in the original units?**')
        st.write('Return to the coefficient table above. Select one predictor and state what a one-unit increase means, holding other predictors constant when applicable.')
