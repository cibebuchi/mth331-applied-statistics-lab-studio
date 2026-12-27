"""Week 1 Friday workspace: one data choice, simple independent calculations.

No hidden A/B/C/D activities and no need to repeat Wednesday's sequence.
Students can investigate several variables and save all figures/results.
"""
from __future__ import annotations
import io

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from guided_studio import _dataset, evidence_key
from visual_studio import nice, value_label, numeric_cols, category_cols

WEEK = 1


def _save(heading, description, dataset, variable, values, figure=None):
    """Record a distinct result for every dataset/variable/category/figure type."""
    identity = st.session_state.get('guided_data_commit_1_group', {}).get('identity', dataset)
    rid = evidence_key(WEEK, heading, identity, variable, 1, {'description': description})
    results = st.session_state.setdefault('group_evidence_1', {})
    results[rid] = {
        'question': heading,
        'step': 1,
        'step_title': description,
        'results': values,
        'formula': '',
        'interpretation_hint': description,
        'variable': variable,
        'dataset': dataset,
    }
    if figure is not None:
        output = io.BytesIO()
        figure.tight_layout()
        figure.savefig(output, format='png', dpi=165, bbox_inches='tight')
        png = output.getvalue()
        st.session_state.setdefault('group_figures_1', {})[rid] = png
        st.pyplot(figure, use_container_width=True)
        st.download_button('Download this graph (PNG)', png,
                           file_name=f'MTH331_Week1_Group_Figure_{rid}.png', mime='image/png',
                           key=f'week1_group_plot_download_{rid}')
        plt.close(figure)
    st.success('Saved to Notebook and PowerPoint. You can choose another variable and repeat.')
    return rid


def _group_summary(data, num, cat):
    frame = data[[num, cat]].dropna().copy()
    grouped = frame.groupby(cat, observed=True)[num]
    result = grouped.agg(['count', 'mean', 'median'])
    result.columns = ['Observations', 'Mean', 'Median']
    return frame, result


def week1_group_workspace():
    """The four numbered research tasks share one approachable analysis screen."""
    chosen = _dataset(WEEK, 'group')
    if chosen is None:
        return
    data, available, dataset = chosen
    numerical = [name for name in numeric_cols(data) if name in available]
    categories = [name for name in category_cols(data) if name not in numerical
                  and 2 <= data[name].nunique(dropna=True) <= 10]
    # Some numeric-coded variables (e.g. 0/1) identify groups. Treat them as
    # categories if the data contains no ordinary categorical field.
    if not categories:
        categories = [name for name in category_cols(data) if name not in ('student_id','customer_id','person_id')
                      and 2 <= data[name].nunique(dropna=True) <= 10]

    st.markdown('#### 1. Describe the dataset')
    st.write('Start with the selected dataset: what does a row represent, and which variables are numerical or categorical? The data table is available above under **View the selected dataset**.')
    if st.button('Show and save dataset summary', key='week1_group_overview'):
        counts = {
            'Observations': int(len(data)),
            'Variables': int(len(data.columns)),
            'Missing values': int(data.isna().sum().sum()),
            'Numerical variables': ', '.join(nice(col) for col in numerical) or 'None',
            'Categorical variables': ', '.join(nice(col) for col in categories) or 'None',
        }
        for label, value in counts.items():
            st.write(f'**{label}:** {value}')
        _save('Describe the dataset', 'Explain the dataset, observations and variable types.',
              dataset, 'All variables', counts)

    if not numerical:
        st.warning('This dataset needs a numerical variable for the remaining questions.')
        return
    st.markdown('#### 2. Compare the mean and median')
    num = st.selectbox('Choose a numerical variable', numerical, format_func=nice,
                       key='week1_group_numerical')
    st.caption('Repeat this calculation for each numerical variable in your dataset.')
    mean_key = (dataset, num)
    if st.button('Calculate mean and median', key='week1_group_mean_button'):
        st.session_state['week1_group_mean_reveal'] = mean_key
    if st.session_state.get('week1_group_mean_reveal') == mean_key:
        x = pd.to_numeric(data[num], errors='coerce').dropna()
        mean = float(x.mean()); median = float(x.median())
        tolerance = max(.01, abs(mean) * .01)
        if mean > median + tolerance:
            observation = 'The mean exceeds the median, which can suggest right skew.'
        elif mean < median - tolerance:
            observation = 'The mean is below the median, which can suggest left skew.'
        else:
            observation = 'The mean and median are close, which can be consistent with a fairly symmetric distribution.'
        st.latex(r'\bar{x}=\frac{\sum x_i}{n}')
        values = {'Mean': round(mean, 3), 'Median': round(median, 3),
                  'Observations used': len(x), 'Skewness clue': observation}
        for label, value in values.items():
            st.write(f'**{label}:** {value}')
        st.info('Comparing the mean with the median gives a first clue, **not proof** of skewness. Check the shape of the distribution before concluding.')
        fig, ax = plt.subplots(figsize=(7.5, 3.8))
        ax.hist(x, bins='auto', edgecolor='white', color='#5287ac')
        ax.axvline(mean, color='#b44545', ls='--', lw=2, label='Mean')
        ax.axvline(median, color='#247347', ls=':', lw=2, label='Median')
        ax.set(xlabel=nice(num), ylabel='Number of observations', title=f'Distribution of {nice(num)}')
        ax.legend()
        _save('Mean, median and skewness',
              'Compare the mean, median and distribution shape to discuss possible skewness.',
              dataset, nice(num), values, fig)

    st.markdown('#### 3. Display numerical values across categories')
    if not categories:
        st.info('No suitable categorical variable was found. Choose another dataset or upload one that identifies groups.')
        return
    cat = st.selectbox('Choose a categorical variable', categories, format_func=nice,
                       key='week1_group_category')
    graph_type = st.radio('Choose a graph',
                          ['Bar chart of group averages', 'Distribution within each category'],
                          horizontal=True, key='week1_group_distribution_type')
    plot_key = (dataset, num, cat, graph_type)
    if st.button('Show distribution graph', key='week1_group_distribution_button'):
        st.session_state['week1_group_distribution_reveal'] = plot_key
    if st.session_state.get('week1_group_distribution_reveal') == plot_key:
        frame, summaries = _group_summary(data, num, cat)
        if summaries.empty:
            st.warning('There are no usable observations for this pair of variables.')
        else:
            display = summaries.reset_index().rename(columns={cat: nice(cat)}).round(2)
            st.dataframe(display, hide_index=True, use_container_width=True)
            fig, ax = plt.subplots(figsize=(8.3, 4.4))
            if graph_type == 'Bar chart of group averages':
                ax.bar([value_label(v) for v in summaries.index], summaries['Mean'], color='#5287ac')
                ax.set(ylabel=f'Average {nice(num)}')
            else:
                for category, sample in frame.groupby(cat, observed=True):
                    ax.hist(sample[num], bins='auto', alpha=.4, label=value_label(category))
                ax.set(ylabel='Number of observations')
                ax.legend(title=nice(cat))
            ax.set(xlabel=nice(cat) if graph_type.startswith('Bar') else nice(num),
                   title=f'{nice(num)} across {nice(cat)}')
            ax.tick_params(axis='x', labelrotation=15)
            numbers = {str(value_label(group)): f"n={int(row['Observations'])}, mean={row['Mean']:.2f}, median={row['Median']:.2f}"
                       for group, row in summaries.iterrows()}
            st.info('Describe how the measurements differ between categories. Different group averages alone do not establish the cause of a difference.')
            _save('Numerical values across categories',
                  f'{graph_type}: {nice(num)} across {nice(cat)}',
                  dataset, f'{nice(num)} by {nice(cat)}', numbers, fig)

    st.markdown('#### 4. Compare categories with a boxplot')
    st.write('Use the same variables, or change the selections above. Compare the median, spread and unusual values in each group.')
    box_key = (dataset, num, cat)
    if st.button('Show boxplots by category', key='week1_group_box_button'):
        st.session_state['week1_group_box_reveal'] = box_key
    if st.session_state.get('week1_group_box_reveal') == box_key:
        frame, summaries = _group_summary(data, num, cat)
        if summaries.empty:
            st.warning('There are no usable observations for this comparison.')
        else:
            grouped = list(frame.groupby(cat, observed=True))
            fig, ax = plt.subplots(figsize=(8.3, 4.4))
            ax.boxplot([subset[num].to_numpy() for _, subset in grouped],
                       tick_labels=[value_label(group) for group, _ in grouped], showfliers=True)
            ax.set(xlabel=nice(cat), ylabel=nice(num),
                   title=f'Boxplots of {nice(num)} by {nice(cat)}')
            ax.tick_params(axis='x', labelrotation=15)
            st.dataframe(summaries.reset_index().rename(columns={cat:nice(cat)}).round(2),
                         hide_index=True, use_container_width=True)
            st.info('The line in each box is the median. Compare typical values, the middle half of the observations, and any possible outliers.')
            numbers = {str(value_label(group)): f"median={row['Median']:.2f}, n={int(row['Observations'])}"
                       for group, row in summaries.iterrows()}
            _save('Boxplot comparison across categories',
                  f'Compare the spread and median of {nice(num)} by {nice(cat)}.',
                  dataset, f'{nice(num)} by {nice(cat)}', numbers, fig)
