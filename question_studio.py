"""Question-first, two-track teaching experiences for probability and inference.

Student mode reveals numerical solutions and figures, never model-provided written
conclusions. Instructor mode gives worked explanations and interpretation.
"""
from __future__ import annotations
import io,math,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import streamlit as st
from question_engine import (table_probabilities,probability_simulation,bayes,bayes_from_student_counts,discrete_moments,
    discrete_distribution,normal_probability,exponential_probability,sample_means,mean_interval,
    bootstrap_interval,single_mean_test,welch_summary,paired_summary,anova_groups)
from visual_studio import nice,shown_df

ROOT=Path(__file__).resolve().parent


def directions(demo,question,why=None):
    st.markdown('#### Try this question' if demo else '#### Your question')
    st.info(question)
    if why and demo:st.caption(why)


def number(label,value,key,minimum=None,maximum=None,step=None):
    # Streamlit requires value, bounds and step to have matching numeric types.
    cast=int if isinstance(value,(int,np.integer)) and not isinstance(value,bool) else float
    kw={'value':cast(value),'key':key}
    if minimum is not None:kw['min_value']=cast(minimum)
    if maximum is not None:kw['max_value']=cast(maximum)
    if step is not None:kw['step']=cast(step)
    return st.number_input(label,**kw)


def definitions(terms):
    if not terms:return
    with st.expander('Terms and formula symbols',expanded=False):
        for term,description in terms:st.write(f'**{term}:** {description}')


def result(label,value,detail='',decimals=4):
    st.metric(label,f'{value:,.{decimals}f}' if isinstance(value,(float,np.floating)) else str(value))
    if detail:st.caption(detail)


def teaching(demo,steps,interpretation,notes=None):
    if demo:
        st.markdown('#### Solution')
        for i,step in enumerate(steps,1):st.write(f'**Step {i}.** {step}')
        st.success('**What this result means:** '+interpretation)
        if notes:st.caption('**Model assumption:** '+notes)
    else:
        st.markdown('#### Your interpretation')
        st.caption('Use the answer and chart to write your own conclusion.')
        st.session_state['_interpret_counter']=st.session_state.get('_interpret_counter',0)+1
        suffix=st.session_state['_interpret_counter']
        st.text_area('Explain the result, including its units and any limitations',key='student_interpretation_'+str(st.session_state.get('week',0))+'_'+str(st.session_state.get('activity','analysis'))+'_'+str(suffix),height=100)


def chart(fig,week,part):
    ax=fig.axes[0] if fig.axes else None
    if ax is not None:
        ax.spines['right'].set_visible(False);ax.spines['top'].set_visible(False)
    fig.tight_layout()
    st.pyplot(fig,use_container_width=True,clear_figure=False)
    stream=io.BytesIO();fig.savefig(stream,format='png',dpi=180,bbox_inches='tight',facecolor='white')
    st.download_button('Download this figure',stream.getvalue(),file_name=f'MATH331_Week_{week}_{part}.png',mime='image/png',key=f'fig_{week}_{part}')
    plt.close(fig)
    return stream.getvalue()


def save_record(week,demo,title,question,results,chart_png=None):
    # Each tab has its own result; the notebook collects ALL of them in one report.
    track='demo' if demo else 'student'
    group_key=f'record_{week}_{track}'
    subkey=f'problems_{week}_{track}'
    problems=st.session_state.setdefault(subkey,{})
    clean={nice(k):float(v) if isinstance(v,(np.floating,np.integer)) else v
           for k,v in results.items() if np.isscalar(v)}
    problems[title]={'question':question,'metrics':clean}
    combined={}
    for problem,entry in problems.items():
        for key,value in entry['metrics'].items():combined[problem+' - '+key]=value
    st.session_state[group_key]={
        'week':week,'track':track,'dataset':'Classroom problems' if demo else 'Independent question set',
        'method':' and '.join(problems),'question':question,'metrics':combined,
        'chart_png':chart_png, 'interpretation':''}
    data=pd.DataFrame([{'Problem':title,'Result':key,'Value':str(value)} for key,value in clean.items()])
    st.download_button('Download numerical answers (CSV)',data.to_csv(index=False).encode(),
        file_name=f'MATH331_Week_{week}_{title.replace(" ", "_")}_Answers.csv',
        mime='text/csv',key=f'answers_{week}_{title}_{track}')


def probability_week(demo):
    first,second,third=st.tabs(['Joint and conditional probability','Probability rules','Live coin simulation'])
    with first:
        options=['Support tickets by region','Students and assignment completion'] if demo else ['School club and examination results','Library membership and borrowing']
        which=st.selectbox('Choose a practice question',options,key=f'3problem{demo}')
        if demo: defaults=(150,50,100,100) if which==options[0] else (48,12,24,16)
        else:defaults=(35,15,20,30) if which==options[0] else (27,13,14,26)
        labels=('North','South','Resolved','Not resolved') if which==options[0] else (('Submitted work','Did not submit','Passed exam','Did not pass') if demo else (('Club member','Not a club member','Passed exam','Did not pass') if which==options[0] else ('Library member','Not a library member','Borrowed a book','Did not borrow')))
        question=f'A table separates {labels[0].lower()} and {labels[1].lower()}, and shows {labels[2].lower()} versus {labels[3].lower()}. What percentage satisfy BOTH {labels[0].lower()} and {labels[2].lower()}? Among those who {labels[2].lower()}, what percentage are in {labels[0].lower()}?'
        directions(demo,question,'Joint means BOTH events. Conditional means GIVEN one event has occurred.')
        cols=st.columns(4); counts=[]
        for idx,(r,c) in enumerate([(0,0),(0,1),(1,0),(1,1)]):
            with cols[idx]:counts.append(int(number(f'{labels[r]}: {labels[c+2]}',defaults[idx],f'3c{demo}{idx}',0,10000,1)))
        a,b,c,d=counts
        data=pd.DataFrame([[a,b,a+b],[c,d,c+d],[a+c,b+d,sum(counts)]],columns=[labels[2],labels[3],'Total'],index=[labels[0],labels[1],'Total'])
        st.dataframe(data,use_container_width=True)
        m=table_probabilities(a,b,c,d)
        if m['total']==0:st.warning('Enter nonzero counts.');return
        st.caption('Joint probability: divide the overlap by ALL observations. Conditional probability: divide the overlap by the number of observations in the group already given.')
        with st.expander('View the probability formulas',expanded=False):
            st.latex(r'P(A\cap B)=\frac{\text{Count in both A and B}}{\text{Total count}}')
            st.latex(r'P(A\mid B)=\frac{\text{Count in both A and B}}{\text{Count in B}}')
        definitions([('A',labels[0]),('B',labels[2]),('∩','Means the two events happen together.'),('P(A | B)','Probability of A among observations already known to be in B.')])
        st.subheader('Numerical answers')
        left,right=st.columns(2)
        with left:result('Joint: A and B',m['joint'],'Denominator: all cases')
        with right:result('Conditional: A given B',m['a_given_b'],'Denominator: only the cases in B')
        result('Reverse conditional: B given A',m['b_given_a'],'Denominator: only the cases in A')
        if demo:
            teaching(True,[f'There are {m["total"]} cases altogether.',f'There are {a} cases in both selected events.',f'Joint probability = {a}/{m["total"]} = {m["joint"]:.3f}.',f'Among the {a+c} cases with outcome B, {a} belong to A: {m["a_given_b"]:.3f}.'],
                     'The joint probability uses ALL cases. The conditional probability changes the denominator to cases that satisfy the given condition.')
        else:teaching(False,[],None)
        save_record(3,demo,'Joint and conditional probability',question,{k:v for k,v in m.items() if np.isscalar(v)})
    with second:
        directions(demo,'Using the same two events, find P(A), P(B), P(A or B), and decide whether the events are independent.')
        st.caption('“A or B” includes everyone satisfying at least one condition. Subtract the overlap once so it is not counted twice.')
        with st.expander('View the union and independence formulas',expanded=False):
            st.latex(r'P(A\cup B)=P(A)+P(B)-P(A\cap B)')
            st.latex(r'\text{Independent when } P(A\cap B)=P(A)P(B)')
        definitions([('∪','A or B: at least one of the events occurs.'),('Independent events','Knowing B happened does not alter the probability of A.')])
        table_prob=table_probabilities(*counts)
        result('P(A or B)',table_prob['a_or_b'])
        result('P(A) × P(B)',table_prob['a']*table_prob['b'])
        if demo:
            teaching(True,[f'P(A) = {table_prob["a"]:.3f} and P(B) = {table_prob["b"]:.3f}.',f'Add these and subtract the overlap: {table_prob["a_or_b"]:.3f}.',f'Compare P(A and B) = {table_prob["joint"]:.3f} with P(A)P(B) = {table_prob["a"]*table_prob["b"]:.3f}.'],
                      'A union includes A, B or both. The overlap must be subtracted once to avoid double counting.')
        else:teaching(False,[],None)
        save_record(3,demo,'Probability union and independence',question,{'P(A or B)':table_prob['a_or_b'],'P(A)P(B)':table_prob['a']*table_prob['b']})
    with third:
        directions(demo,'Repeat a coin toss many times. How does the cumulative proportion of heads behave as the number of tosses increases?')
        p=st.slider('Probability of heads on each toss',0.0,1.0,.5 if demo else .35,.05,key=f'3p{demo}')
        n=st.slider('Maximum number of tosses',20,2000,500 if demo else 700,20,key=f'3n{demo}')
        seed=int(number('Simulation seed (same value gives the same experiment)',331 if demo else 2027,f'3seed{demo}',1,100000,1))
        heads,curve=probability_simulation(p,n,seed)
        st.caption('Theoretical probability is the assumed chance of heads on one toss. Experimental probability is heads obtained so far divided by tosses completed.')
        st.latex(r'\hat p_t=\frac{\text{Number of heads in first }t\text{ tosses}}{t}')
        definitions([('t','Number of tosses completed so far.'),('p̂ₜ','Cumulative experimental probability at toss t.'),('p','Theoretical probability of heads on one toss.')])
        fig,ax=plt.subplots(figsize=(9,4));ax.plot(np.arange(1,n+1),curve,label='Cumulative experimental probability',lw=1.5);ax.axhline(p,ls='--',label=f'Theoretical probability: {p:.2f}')
        ax.set(xlabel='Coin toss number',ylabel='Proportion of heads so far',ylim=(0,1),title='Experimental probability across all tosses');ax.legend()
        image=chart(fig,3,'Coin_Simulation_'+('Demo' if demo else 'Assignment'))
        result('Observed probability after last toss',float(heads.mean()))
        result('Theoretical probability',p)
        teaching(demo,[f'{int(heads.sum())} of {n} tosses landed heads.',f'Observed probability = {int(heads.sum())}/{n} = {heads.mean():.3f}.'],
            'The cumulative line fluctuates, particularly at small sample sizes, and generally stabilizes around the theoretical benchmark as trials increase. Individual simulations may differ.',
            'Tosses must be independent and their probability of heads stays fixed.') if demo else teaching(False,[],None)
        save_record(3,demo,'Cumulative probability simulation','What happens as the number of tosses increases?',{'n':n,'probability of heads':p,'observed probability':float(heads.mean())},image)


def bayes_week(demo):
    revision_tab,expectation_tab=st.tabs(['Bayes theorem: study and exam results','Expected value and variance'])
    with revision_tab:
        st.markdown('#### Why this question matters')
        st.write('Sometimes the information is reversed. We may know how many **workshop attendees passed**, but want to know how many of the students **who passed attended the workshop**. Bayes’ theorem helps us reverse the question.')
        if demo:
            scenarios={
                'Revision workshop and exam results': ('Attended revision workshop','Did not attend workshop','Passed exam','Did not pass exam',(48,12,16,24)),
                'Tutoring sessions and course results': ('Attended tutoring','Did not attend tutoring','Passed course','Did not pass course',(54,16,18,12)),
                'Practice quiz and examination': ('Completed practice quiz','Did not complete practice quiz','Passed exam','Did not pass exam',(63,17,8,12)),
            }
        else:
            scenarios={
                'Study group and examination': ('Joined study group','Did not join study group','Passed exam','Did not pass exam',(42,18,18,22)),
                'Review video and examination': ('Watched review video','Did not watch video','Passed exam','Did not pass exam',(55,15,12,18)),
                'Tutorial attendance and assessment': ('Attended tutorial','Did not attend tutorial','Passed assessment','Did not pass assessment',(36,14,21,29)),
            }
        scenario=st.selectbox('Choose a classroom example',list(scenarios),key=f'4scenario{demo}')
        attend,no_attend,pass_label,fail_label,defaults=scenarios[scenario]
        directions(demo,f'In a group of students, some {attend.lower()} and others did not. Some passed and others did not. If we choose a student who **passed**, what is the probability that the student **{attend.lower()}**?')
        st.caption('Edit the four counts if you want to change the example. The table, calculation and graph update together.')
        count_labels=[f'{attend} AND {pass_label.lower()}',f'{attend} AND {fail_label.lower()}',f'{no_attend} AND {pass_label.lower()}',f'{no_attend} AND {fail_label.lower()}']
        columns=st.columns(2)
        inputs=[]
        for j,(label,preset) in enumerate(zip(count_labels,defaults)):
            with columns[j%2]:
                inputs.append(int(number(label,preset,f'4count{demo}_{scenario}_{j}',0,100000,1)))
        passed_attended,failed_attended,passed_other,failed_other=inputs
        total=sum(inputs)
        passed_total=passed_attended+passed_other
        attended_total=passed_attended+failed_attended
        if not total or not passed_total or not attended_total:
            st.warning('Enter at least one student who passed and at least one who participated in the activity.')
            return
        table=pd.DataFrame({
            'Student group':[attend,no_attend,'Total'],
            pass_label:[passed_attended,passed_other,passed_total],
            fail_label:[failed_attended,failed_other,failed_attended+failed_other],
            'Total':[attended_total,passed_other+failed_other,total]})
        st.markdown('#### Step 1: Read the two-way table')
        st.dataframe(table,hide_index=True,use_container_width=True)
        st.caption(f'Only students who **{pass_label.lower()}** count in the new reference group: {passed_total} students.')
        metrics=bayes_from_student_counts(*inputs)
        probability=metrics['posterior']
        prior=metrics['prior']
        likelihood=metrics['likelihood']
        prob_pass=metrics['evidence']
        st.markdown('#### Step 2: Calculate the probability')
        st.write(f'**Question:** Among the **{passed_total}** students who passed, **{passed_attended}** participated in the activity.')
        st.latex(r'\frac{\text{Passed AND participated}}{\text{All who passed}}='
                 +r'\frac{' +str(passed_attended)+r'}{' +str(passed_total)+r'}'
                 +r'='+format(probability,'.3f'))
        first,second=st.columns(2)
        with first: result('Among students who passed, percentage who participated',100*probability,decimals=1)
        with second: result('Total students who passed',passed_total)
        fig,ax=plt.subplots(figsize=(8,3.8))
        ax.bar(['Passed: participated','Passed: did not participate'],[passed_attended,passed_other])
        for j,num in enumerate((passed_attended,passed_other)):
            ax.text(j,num+max(1,passed_total*.02),str(num),ha='center',fontsize=11)
        ax.set(xlabel='Participation among students who passed',ylabel='Number of students',title='Who belongs to the group that passed?')
        ax.set_ylim(0,max(1,passed_attended,passed_other)*1.22)
        img=chart(fig,4,'Bayes_'+('Demo' if demo else 'Assignment'))
        with st.expander('How does this relate to Bayes’ theorem?',expanded=False):
            st.write('The **starting probability** (prior) is the proportion of ALL students who participated. The **likelihood** is the proportion of PARTICIPANTS who passed. Bayes’ theorem combines these to answer the reversed question.')
            st.latex(r'P(\text{Participated}\mid\text{Passed})='
                     r'\frac{P(\text{Passed}\mid\text{Participated})\,P(\text{Participated})}'
                     r'{P(\text{Passed})}')
            st.write(f'Participated before knowing the result: {attended_total}/{total} = {prior:.3f}.')
            st.write(f'Passed among participants: {passed_attended}/{attended_total} = {likelihood:.3f}.')
            st.write(f'Passed among all students: {passed_total}/{total} = {prob_pass:.3f}.')
            st.write(f'Bayes’ calculation: ({likelihood:.3f} × {prior:.3f}) ÷ {prob_pass:.3f} = {probability:.3f}.')
            definitions([('P','Probability, or chance.'),('Attended | Passed','Among those who passed, the chance they attended.'),('Prior probability','What proportion participated before knowing exam results.'),('Likelihood','What proportion of participants passed.'),('Updated probability','What proportion of students who passed participated.')])
        if demo:
            teaching(True,[f'There are {passed_total} students who passed, regardless of attendance.',
                          f'Of those who passed, {passed_attended} participated in the activity.',
                          f'Divide: {passed_attended}/{passed_total} = {probability:.3f} = {100*probability:.1f}%.'],
                f'If a student is known to have passed, the chance that the student attended is {100*probability:.1f}%. This describes an association; it does not by itself prove that attendance caused the result.')
        else:teaching(False,[],None)
        save_record(4,demo,'Bayes: students and exam results',scenario,
                {'students total':total,'students passed':passed_total,'passed and participated':passed_attended,
                 'starting probability of attendance':prior,'passed among attendees':likelihood,
                 'participation among students who passed':probability},img)
    with expectation_tab:
        directions(demo,'Suppose we record how many late assignments a student submits during a week. What is the long-run average count, and how much might the count vary?')
        data=([0,1,2],[.2,.5,.3]) if demo else ([0,2,4],[.3,.4,.3])
        st.caption('Each number is a possible weekly count. Its probability describes the long-run chance of that count. The probabilities must add up to 1.')
        x=[];pr=[]
        cells=st.columns(3)
        for i,col in enumerate(cells):
            with col:
                x.append(float(number(f'Outcome {i+1}',float(data[0][i]),f'4x{demo}{i}',-100.,100.,1.)))
                pr.append(float(number(f'Probability {i+1}',float(data[1][i]),f'4prob{demo}{i}',0.,1.,.05)))
        if not np.isclose(sum(pr),1):st.warning(f'Probabilities must add up to 1. Current total: {sum(pr):.2f}.');return
        m=discrete_moments(x,pr)
        st.caption('Expected value: multiply each possible count by its chance and add. Variance: calculate the probability-weighted squared distances from that average.')
        with st.expander('View the mathematical formulas',expanded=False):
            st.latex(r'E(X)=\sum x_i P(X=x_i)')
            st.latex(r'\mathrm{Var}(X)=\sum (x_i-E(X))^2P(X=x_i)')
        definitions([('xᵢ','One possible numeric outcome.'),('P(X=xᵢ)','Probability of that outcome.'),('E(X)','Expected value, or long-run average.'),('Var(X)','Probability-weighted squared difference from the expected value.')])
        result('Expected number per week',m['mean']);result('Variance in weekly counts',m['variance'])
        table=pd.DataFrame({'Possible weekly count':x,'Chance of that count':pr,'Count × chance':[x[i]*pr[i] for i in range(3)]})
        st.dataframe(table,hide_index=True,use_container_width=True)
        if demo:
            teaching(True,['Multiply each outcome by its probability: '+ ' + '.join(f'({x[i]:g} × {pr[i]:.2f})' for i in range(3)),f'Add the products to obtain the mean {m["mean"]:.3f}.',f'Take each squared distance from {m["mean"]:.3f}, weight by probability, and add to obtain variance {m["variance"]:.3f}.'],
                 'Expected value is a long-run average, not necessarily one of the possible outcomes. Variance measures uncertainty around that average.')
        else:teaching(False,[],None)
        save_record(4,demo,'Expected value and variance','Discrete expectation problem',m)


def distribution_week(demo):
    bin_tab,pois_tab,compare=st.tabs(['Binomial: successes in fixed trials','Poisson: event counts in an interval','Compare models'])
    with bin_tab:
        context='heads in coin tosses' if demo else 'successful deliveries out of attempts'
        directions(demo,f'What is the probability of obtaining a chosen number of {context}?')
        n=int(number('Number of trials (n)',3 if demo else 10,f'5n{demo}',1,60,1))
        p=st.slider('Probability of success in each trial (p)',0.,1.,.5 if demo else .3,.05,key=f'5p{demo}')
        k=int(number('Number of successes (k)',min(2 if demo else 4,n),f'5k{demo}',0,n,1))
        tail=st.radio('Which probability?', ['Exactly','At least','At most'],horizontal=True,key=f'5tailb{demo}')
        v=discrete_distribution('Binomial',n,p,k=k,tail=tail)
        st.caption('Binomial probability uses the number of trials, the chance of success, and the required number of successes.')
        with st.expander('View the mathematical formula',expanded=False): st.latex(r'P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}')
        definitions([('n','Fixed number of trials.'),('k','Number of successes of interest.'),('p','Probability of success on every trial.'),('X','Random number of successes.'),('Exactly / at least / at most','Equal to k / k or more / k or fewer.')])
        result('Calculated probability',v['probability']);result('Expected number of successes',v['mean'])
        fig,ax=plt.subplots(figsize=(8,4));bars=ax.bar(v['x'],v['mass']);
        for bar,x in zip(bars,v['x']):
            if (x==k if tail=='Exactly' else x>=k if tail=='At least' else x<=k):bar.set_edgecolor('black');bar.set_linewidth(2.)
        ax.set(xlabel=f'Number of successes in {n} trials',ylabel='Probability of exactly this many successes',title='Binomial distribution: each bar is one possible count')
        img=chart(fig,5,'Binomial_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'There are exactly {n} independent trials, each with success probability {p:.2f}.',f'The required count is {k}, and the question asks for “{tail.lower()}.”',f'The distribution calculation gives {v["probability"]:.4f}.'],
            f'The probability of {tail.lower()} {k} successes in {n} trials is {v["probability"]:.3f}. The vertical axis represents probability for each individual count; outlined bars identify the counts added for this question.',
            'Fixed number of independent trials, two outcomes per trial and a constant success probability.')
        else:teaching(False,[],None)
        save_record(5,demo,'Binomial distribution',context,{'trials':n,'success probability':p,'target successes':k,'probability':v['probability']},img)
    with pois_tab:
        unit='hour' if demo else '30-minute interval'
        directions(demo,f'Suppose calls arrive independently at a constant average rate. What is the probability of receiving a certain number of calls in one {unit}?')
        lam=number(f'Average number of events per {unit} (λ)',3. if demo else 5.,f'5lam{demo}',.1,30.,.5)
        k=int(number(f'Observed event count per {unit} (k)',2 if demo else 4,f'5kp{demo}',0,50,1))
        tail=st.radio('Which probability?', ['Exactly','At least','At most'],horizontal=True,key=f'5tailp{demo}')
        v=discrete_distribution('Poisson',lam=lam,k=k,tail=tail)
        st.caption('Poisson probability uses the average number of events in one interval and the event count of interest.')
        with st.expander('View the mathematical formula',expanded=False): st.latex(r'P(X=k)=\frac{e^{-\lambda}\lambda^k}{k!}')
        definitions([('λ','Average number of events during the chosen interval.'),('k','Number of events asked about.'),('e','Mathematical constant approximately 2.718.'),('k!','Factorial: 1 × 2 × ... × k.'),('X','Number of calls during the interval.')])
        result('Calculated probability',v['probability']);result('Expected count in this interval',v['mean'])
        fig,ax=plt.subplots(figsize=(8,4));bars=ax.bar(v['x'],v['mass']);
        for bar,x in zip(bars,v['x']):
            if (x==k if tail=='Exactly' else x>=k if tail=='At least' else x<=k):bar.set_edgecolor('black');bar.set_linewidth(2.)
        ax.set(xlabel=f'Number of calls in one {unit}',ylabel='Probability of exactly this many calls',title='Poisson distribution: probability of each event count')
        img=chart(fig,5,'Poisson_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'Choose the interval: one {unit}.',f'Average arrivals in that interval: λ = {lam:.2f}.',f'Find the probability for {tail.lower()} {k} events: {v["probability"]:.4f}.'],
            f'This predicts event counts in a fixed time window, not the waiting time until the next call. The x-axis counts calls; the y-axis shows the probability for each count.',
            'Events occur independently at a constant average rate during the chosen interval.')
        else:teaching(False,[],None)
        save_record(5,demo,'Poisson distribution',unit,{'events per interval':lam,'target events':k,'probability':v['probability']},img)
    with compare:
        st.markdown('#### Why do the x-axes differ?')
        st.write(f'**Binomial:** x counts successes out of a fixed {n} attempts, so only 0 to {n} are possible.')
        st.write(f'**Poisson:** x counts arrivals per {unit}, with no predetermined maximum, so the horizontal scale is longer.')
        st.caption('Both vertical axes represent probability of an exact count. “At least” or “at most” combines several bars.')
        df=pd.DataFrame({'Feature':['Question','Fixed number of trials?','Main parameter','Typical example'],
                         'Binomial':['How many successes?','Yes','n and p','Heads in 3 coin tosses'],
                         'Poisson':['How many events in a period?','No','λ','Calls in one hour']})
        st.dataframe(df,hide_index=True,use_container_width=True)
        st.markdown('**Practice:** Which model would you select for exactly 2 defective items among 10 inspected items? Which model for exactly 2 calls in one hour?')
        if demo:st.success('**Answer:** Binomial for 2 of 10 items if independent with constant defect probability; Poisson for calls in one hour if a constant-rate independent-arrival model is appropriate.')
        else:st.text_area('Explain why each model fits its question',key='5compareassign')


def continuous_week(demo):
    normtab,exptab=st.tabs(['Normal distribution: numerical measurements','Exponential: time until next event'])
    with normtab:
        scenarios=['Examination scores','Manufactured item lengths'] if demo else ['Packaging weights','Daily temperature model']
        s=st.selectbox('Select the problem',scenarios,key=f'6normalprob{demo}')
        mu0,sig0,x0={'Examination scores':(70.,10.,80.),'Manufactured item lengths':(50.,5.,55.),'Packaging weights':(200.,12.,215.),'Daily temperature model':(25.,4.,30.)}[s]
        unit={'Examination scores':'points','Manufactured item lengths':'centimeters','Packaging weights':'grams','Daily temperature model':'degrees Celsius'}[s]
        directions(demo,f'For this classroom question, assume {s.lower()} follow an approximately normal distribution. What fraction of observations are below, above, or between chosen values?')
        mu=number('Population mean (μ)',mu0,f'6mu{demo}_{s}',-1000.,1000.,1.)
        sig=number('Population standard deviation (σ)',sig0,f'6sig{demo}_{s}',.1,500.,1.)
        kind=st.radio('What probability do you want?', ['Below','Above','Between'],horizontal=True,key=f'6kind{demo}')
        x=number('First threshold (x)',x0,f'6x{demo}_{s}',-1000.,1900. if kind=='Between' else 2000.,1.)
        y=number('Upper threshold (when selecting Between)',x+10.,f'6y{demo}_{s}',x+.1,2000.,1.) if kind=='Between' else x+10.
        r=normal_probability(mu,sig,x,y,kind)
        st.caption('A z-score tells how many standard deviations a measurement is above or below the mean.')
        with st.expander('View the z-score formula',expanded=False):st.latex(r'z=\frac{x-\mu}{\sigma}')
        definitions([('x','The threshold or measurement.'),('μ','Population mean, the center of the normal curve.'),('σ','Population standard deviation, how spread out values are.'),('z','Number of standard deviations between x and the mean.'),('Probability','Area under the density curve, not the curve height at one point.')])
        result('Probability',r['probability']);result('First threshold z-score',r['z_left'])
        values=np.linspace(mu-4*sig,mu+4*sig,500);density=stats.norm.pdf(values,mu,sig)
        area=(values<=x if kind=='Below' else values>=x if kind=='Above' else (values>=x)&(values<=y))
        fig,ax=plt.subplots(figsize=(8,4));ax.plot(values,density,label='Normal density');ax.fill_between(values,0,density,where=area,alpha=.3,label='Probability requested');ax.axvline(mu,ls='--',label='Mean')
        ax.set(xlabel=f'{s} ({unit})',ylabel=f'Probability density (per {unit})',title='Area under the normal curve');ax.legend()
        img=chart(fig,6,'Normal_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'Identify mean μ = {mu:g} and spread σ = {sig:g}.',f'For x = {x:g}, z = ({x:g} − {mu:g})/{sig:g} = {r["z_left"]:.3f}.',f'Use the normal curve area for “{kind.lower()}”: {r["probability"]:.4f}.'],
            f'The shaded area equals the fraction predicted by the normal model. A probability of {r["probability"]:.3f} means about {100*r["probability"]:.1f}% of values under the model meet the condition.',
            'Use a normal model only when the distribution and its mean/standard deviation assumptions are credible; do not fit it blindly to every dataset.')
        else:teaching(False,[],None)
        save_record(6,demo,'Normal distribution',s,{'mean':mu,'standard deviation':sig,'z-score':r['z_left'],'probability':r['probability']},img)
    with exptab:
        scenarios=['Time until next customer-support call','Time until next taxi request'] if demo else ['Time until next service arrival','Time until next call to a help desk']
        s=st.selectbox('Select a waiting-time setting',scenarios,key=f'6expselect{demo}')
        directions(demo,f'Assume arrivals follow a constant-rate Poisson process. What is the probability that the next arrival occurs within a chosen waiting time? Setting: {s}.')
        rate=number('Average number of arrivals per hour (λ)',3. if demo else 2.,f'6rate{demo}',.1,30.,.5)
        t=number('Waiting time (hours)',.5 if demo else 1.,f'6time{demo}',0.,12.,.25)
        mode=st.radio('Probability requested',['Within','After'],horizontal=True,key=f'6expkind{demo}')
        r=exponential_probability(rate,t,mode)
        st.caption('The exponential model calculates how likely the next event is to occur within, or after, a chosen waiting time.')
        with st.expander('View the mathematical formula',expanded=False): st.latex(r'P(T\leq t)=1-e^{-\lambda t}\qquad P(T>t)=e^{-\lambda t}')
        definitions([('T','Nonnegative waiting time until the next event.'),('t','Selected waiting-time threshold in hours.'),('λ','Average arrival rate in events per hour.'),('Mean waiting time','1/λ hours, if the constant-rate arrival model applies.'),('e','Mathematical constant approximately 2.718.')])
        result('Probability',r['probability']);result('Expected waiting time (hours)',r['mean_wait'])
        x=np.linspace(0,max(t*2,5/rate),300);density=stats.expon.pdf(x,scale=1/rate)
        cond=x<=t if mode=='Within' else x>=t
        fig,ax=plt.subplots(figsize=(8,4));ax.plot(x,density,label='Exponential density');ax.fill_between(x,0,density,where=cond,alpha=.3,label='Probability area');ax.axvline(t,ls='--',label=f'{t:g} hours')
        ax.set(xlabel='Time until next event (hours)',ylabel='Probability density (per hour)',title='Exponential waiting time: shaded probability area');ax.legend()
        img=chart(fig,6,'Exponential_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'The arrival rate is λ = {rate:g} events per hour.',f'Mean waiting time is 1/{rate:g} = {1/rate:.3f} hour(s).',f'For {t:g} hour(s), use the “{mode.lower()}” formula to obtain {r["probability"]:.4f}.'],
             f'Under this assumed arrival process, the chance that the next event occurs {"within" if mode=="Within" else "after"} {t:g} hours is {100*r["probability"]:.1f}%.',
             'The exponential waiting-time model requires independent events with a stable average arrival rate. It is not automatically suitable for exam scores, distance traveled, or arbitrary data.')
        else:teaching(False,[],None)
        save_record(6,demo,'Exponential waiting time',s,{'events per hour':rate,'hours':t,'probability':r['probability'],'mean waiting hours':r['mean_wait']},img)


def sampling_week(demo):
    directions(demo,'If we repeatedly take random samples from one population, how much will their averages vary? What changes when a sample contains more observations?')
    names=['Skewed waiting times','Uniform 0 to 100','Normal exam scores']
    pop=st.selectbox('Population to simulate',names,index=0 if demo else 1,key=f'7population{demo}')
    n=st.slider('Observations in each sample',2,100,10 if demo else 30,2,key=f'7n{demo}')
    rep=st.slider('Number of repeated samples',100,1500,500 if demo else 800,100,key=f'7rep{demo}')
    means,answer=sample_means(pop,n,rep,331 if demo else 2027)
    units={'Skewed waiting times':'Mean waiting time (minutes)','Uniform 0 to 100':'Mean measurement (units)','Normal exam scores':'Mean examination score (points)'}[pop]
    distribution_tab,explain_tab=st.tabs(['Sampling experiment','What are we comparing?'])
    with distribution_tab:
        a,b=st.columns(2)
        with a:
            result('Theoretical standard error',answer['true_standard_error'],'Predicted spread of sample means from the known simulated population.')
        with b:
            result('Observed spread of sample means',answer['simulated_se'],'The standard deviation of averages calculated from the repeated simulated samples. This estimates the standard error.')
        fig,ax=plt.subplots(figsize=(8,4))
        ax.hist(means,bins=25,edgecolor='white',density=True)
        ax.axvline(answer['true_mean'],label='True population mean',ls='--')
        ax.set(xlabel=units,ylabel='Probability density',title=f'Sample means from {rep} independent samples')
        ax.legend()
        img=chart(fig,7,'Sampling_'+('Demo' if demo else 'Assignment'))
        st.caption('**Horizontal axis:** the average from one sample. **Vertical axis:** density; the area of bars represents relative frequency. The dashed line is the population mean used in this simulation.')
    with explain_tab:
        st.markdown('#### Why are there two standard errors?')
        st.latex(r'\mathrm{Theoretical\ SE}=\frac{\sigma}{\sqrt{n}}')
        st.write('**σ (sigma):** spread of individual observations in the known simulated population. **n:** number of observations in each sample.')
        st.write('**Theoretical standard error:** how much sample averages should vary according to the population model.')
        st.write('**Observed standard error:** the sample standard deviation of the many averages generated by our simulation.')
        st.write('They will not be identical after a finite number of simulations. If the model and sampling conditions are correct, they should be fairly close.')
        larger=min(200,max(n+10,2*n))
        other_means,other=sample_means(pop,larger,rep,331 if demo else 2027)
        comparison=pd.DataFrame({'Observations per sample':[n,larger],
             'Theoretical standard error':[answer['true_standard_error'],other['true_standard_error']],
             'Observed standard error':[answer['simulated_se'],other['simulated_se']]})
        st.dataframe(comparison.round(3),hide_index=True,use_container_width=True)
        st.caption('A larger sample normally has a smaller standard error. Increasing the NUMBER OF REPETITIONS improves the simulation estimate; increasing the SAMPLE SIZE improves each sample mean’s precision.')
    if demo:
        teaching(True,[f'Generate {rep} independent samples, each containing {n} observations.',
          'Calculate the mean of each sample and display these averages as a histogram.',
          f'The predicted standard error is {answer["true_standard_error"]:.3f}; the simulated spread of the means is {answer["simulated_se"]:.3f}.',
          'Change the observations per sample and compare how the two quantities decrease.'],
          'The sample average changes from sample to sample even when the population stays fixed. A larger sample produces more stable averages; this is why standard error matters when estimating a population mean.',
          'Independent, representative samples are drawn with replacement from a simulated population with finite variance.')
    else:teaching(False,[],None)
    save_record(7,demo,'Sampling distribution','How does sample size affect variability?',
      {'sample size':n,'repetitions':rep,'theoretical standard error':answer['true_standard_error'],
       'observed standard error':answer['simulated_se'],'population mean':answer['true_mean']},img)


def interval_week(demo):
    t1,t2=st.tabs(['Confidence interval from summary statistics','Bootstrap with replacement'])
    with t1:
        directions(demo,'Estimate a population mean from the sample mean, sample standard deviation, and sample size. What confidence interval do you obtain?')
        mu=number('Observed sample mean',70. if demo else 82.,f'9mean{demo}',-10000.,10000.,1.)
        sd=number('Standard deviation',10. if demo else 12.,f'9sd{demo}',.1,1000.,1.)
        n=int(number('Number of observations (n)',25 if demo else 40,f'9n{demo}',3,5000,1))
        confidence=st.select_slider('Confidence level',options=[.80,.90,.95,.99],value=.95,key=f'9conf{demo}',format_func=lambda x:f'{100*x:.0f}%')
        st.caption('**Why Student’s t?** We usually do not know the population standard deviation. Estimating it from the sample adds uncertainty; the t-distribution accounts for that, especially in smaller samples. The sample should be reasonably representative and the t procedure appropriate.')
        spread_choice=st.selectbox('Which information do we have?', ['Population standard deviation unknown: use t interval','Population standard deviation known: use z interval'],key=f'9known{demo}')
        known=spread_choice.startswith('Population standard deviation known')
        ans=mean_interval(mu,sd,n,confidence,known)
        with st.expander('When is the t-based confidence interval appropriate?',expanded=False):
            st.write('When the population standard deviation is unknown, use the sample standard deviation. Under suitable random-sampling and distribution conditions, the t distribution with n − 1 degrees of freedom gives the critical value. A z interval applies when the true population standard deviation is known.')
        st.caption('Start with the sample mean, then add and subtract a margin of error. The margin depends on sample variation, sample size, confidence level, and whether population variation is known.')
        with st.expander('View the confidence interval formula',expanded=False):
            st.latex(r'\text{Confidence interval}=\bar x\pm\text{Critical value}\times\frac{s}{\sqrt n}')
        definitions([('x̄','Sample mean: average of observed values.'),('s','Sample standard deviation; use σ instead if the true population SD is known.'),('n','Number of sample observations.'),('Critical value','z or t multiplier based on confidence level and assumptions.'),('Degrees of freedom','n−1 when estimating population SD using the sample for a one-sample t interval.'),('Margin of error','Multiplier times standard error.')])
        result('Lower endpoint',ans['lower']);result('Upper endpoint',ans['upper']);result('Margin of error',ans['margin'])
        fig,ax=plt.subplots(figsize=(8,2.6));ax.errorbar([mu],[0],xerr=[ans['margin']],fmt='o',capsize=9);ax.axvline(mu,ls='--',label='Sample mean');ax.set(xlabel='Estimated population mean (measurement units)',yticks=[],title=f'{confidence*100:.0f}% confidence interval from the sample');ax.legend()
        img=chart(fig,9,'Confidence_Interval_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'Standard error = {sd:g}/√{n} = {ans["se"]:.3f}.',f'Critical value = {ans["critical"]:.3f} from the {"normal" if known else "t"} distribution.',f'Margin = {ans["critical"]:.3f} × {ans["se"]:.3f} = {ans["margin"]:.3f}.',f'Add and subtract the margin from {mu:g} to obtain [{ans["lower"]:.3f}, {ans["upper"]:.3f}].'],
                     f'If this method were repeated on many comparable random samples, about {100*confidence:.0f}% of the resulting intervals would contain the true population mean.',
                     'The displayed confidence statement assumes appropriate random sampling and the normal/t approximation conditions.')
        else:teaching(False,[],None)
        save_record(9,demo,'Confidence interval','Estimate the population mean',{'mean':mu,'standard error':ans['se'],'lower endpoint':ans['lower'],'upper endpoint':ans['upper']},img)
    with t2:
        directions(demo,'Draw many resamples of the original observations WITH REPLACEMENT. What range of sample means is suggested by the bootstrap distribution?')
        data=np.array([57,61,65,69,70,73,74,78,82,86]) if demo else np.array([42,46,47,50,53,53,57,58,60,65])
        editable=st.text_input('Sample numerical values (comma-separated; edit to explore)',','.join(map(str,data)),key=f'9values{demo}')
        try:values=[float(t.strip()) for t in editable.split(',') if t.strip()]
        except ValueError:st.error('Use comma-separated numbers.');return
        if len(values)<4 or len(values)>50:st.error('Enter between 4 and 50 values.');return
        rep=st.slider('Number of bootstrap resamples',300,2500,1200 if demo else 1500,100,key=f'9repeat{demo}')
        boot,r=bootstrap_interval(values,reps=rep,seed=331 if demo else 2027)
        st.latex(r'\text{Bootstrap sample: draw } n \text{ original observations with replacement}')
        definitions([('With replacement','After selecting an observation, return it so it can be selected again.'),('Bootstrap mean','Mean calculated separately for each resampled dataset.'),('Percentile interval','Middle percentage of the bootstrap means between the lower and upper selected percentiles.')])
        result('Bootstrap interval lower bound',r['lower']);result('Bootstrap interval upper bound',r['upper'])
        fig,ax=plt.subplots(figsize=(8,4));ax.hist(boot,bins=25,edgecolor='white');ax.axvline(r['lower'],ls='--',label='Lower endpoint');ax.axvline(r['upper'],ls='--',label='Upper endpoint');ax.set(xlabel='Mean calculated from one bootstrap sample',ylabel='Number of resamples',title='Bootstrap distribution of sample means');ax.legend()
        img=chart(fig,9,'Bootstrap_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'Original dataset contains {len(values)} values; the mean is {r["mean"]:.3f}.',f'Resample {len(values)} values with replacement and compute the mean. Repeat {rep} times.',f'Read the central 95% of resulting means to obtain [{r["lower"]:.3f}, {r["upper"]:.3f}].'],
             'Bootstrap uncertainty measures how much the estimate might move across repeated samples resembling the original sample. It cannot fix a biased or unrepresentative original sample.',
             'This is a simple percentile bootstrap, which may be inaccurate for very small or heavily skewed samples.')
        else:teaching(False,[],None)
        save_record(9,demo,'Bootstrap interval','Resample the sample mean',{'bootstrap lower':r['lower'],'bootstrap upper':r['upper'],'bootstrap standard error':r['se']},img)


def test_week(demo):
    tab1,tab2=st.tabs(['One-sample t-test (unknown population SD)','One-sample z-test (known population SD)'])
    for kind,tab in [('t',tab1),('z',tab2)]:
      with tab:
        st.caption('Unknown population SD: use the sample standard deviation and a t-distribution.' if kind=='t' else 'Known population SD: use the documented population standard deviation and a normal distribution.')
        directions(demo, 'A department states that the population mean score is 70. Does a new sample provide evidence that the mean differs from 70?' if demo else 'A laboratory claims the population mean measurement is 100. Does the independent sample provide evidence of a difference?')
        m=number('Observed sample mean',74. if demo else 104.,f'10mean{demo}{kind}',-10000.,10000.,1.)
        sd=number('Sample standard deviation (t) or known population SD (z)',10. if demo else 12.,f'10sd{demo}{kind}',.1,10000.,1.)
        n=int(number('Number of observations (n)',25 if demo else 36,f'10n{demo}{kind}',2,5000,1))
        ref=number('Mean claimed under null hypothesis',70. if demo else 100.,f'10ref{demo}{kind}',-10000.,10000.,1.)
        side=st.radio('Alternative hypothesis',['Two-sided','Greater','Less'],horizontal=True,key=f'10side{demo}{kind}')
        alpha=st.select_slider('Significance level',options=[.01,.05,.1],value=.05,key=f'10alpha{demo}{kind}')
        r=single_mean_test(m,sd,n,ref,kind,side,alpha)
        st.caption('Compare the observed sample average with the claimed mean. Divide the difference by its standard error to find the test statistic.')
        with st.expander('View the test-statistic formula',expanded=False):
            st.latex(r't=\frac{\bar x-\mu_0}{s/\sqrt n}' if kind=='t' else r'z=\frac{\bar x-\mu_0}{\sigma/\sqrt n}')
        definitions([('x̄','Sample mean.'),('μ₀','Mean assumed by the null hypothesis.'),('s or σ','Sample standard deviation for t; known population standard deviation for z.'),('n','Sample size.'),('t or z','Difference from the null mean measured in standard errors.'),('p-value','Chance of a statistic this extreme or more extreme, assuming the null hypothesis and model assumptions.'),('α','Threshold chosen BEFORE observing the data.'),('Degrees of freedom','For the t-test: n−1. For the z-test: normal reference distribution, no t degrees of freedom.')])
        result(f'{kind}-statistic',r['statistic']);result('Two-sided or one-sided p-value',r['p'],decimals=6)
        st.caption(f'Reference distribution: {"t with " +str(r["df"])+" degrees of freedom" if kind=="t" else "standard normal z distribution"}.')
        x=np.linspace(-4.7,4.7,550);pdf=(stats.norm.pdf(x) if kind=='z' else stats.t.pdf(x,r['df']))
        cutoff=r['statistic'];mask=(np.abs(x)>=abs(cutoff)) if side=='Two-sided' else (x>=cutoff if side=='Greater' else x<=cutoff)
        fig,ax=plt.subplots(figsize=(8,4));ax.plot(x,pdf);ax.fill_between(x,0,pdf,where=mask,alpha=.35,label='p-value tail area');ax.axvline(cutoff,ls='--',label='Observed test statistic');ax.set(xlabel=f'{kind}-statistic under the null hypothesis',ylabel='Reference probability density',title='Extreme-tail probability for this hypothesis test');ax.legend()
        img=chart(fig,10,'One_Sample_'+kind+'_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'H₀: population mean equals {ref:g}.',f'Standard error = {sd:g}/√{n} = {r["se"]:.3f}.',f'Test statistic = ({m:g} − {ref:g})/{r["se"]:.3f} = {r["statistic"]:.3f}.',f'Get the tail probability from the {"t" if kind=="t" else "normal"} distribution: p={r["p"]:.5f}.',f'Compare p with α={alpha:.2f}: {"reject" if r["reject"] else "do not reject"} H₀.'],
          'Rejecting the null indicates evidence of a difference in the population mean, not proof of a particular practical impact. Failing to reject does NOT prove the means are equal.',
          'Independent sampling, and sufficient normality/large-sample conditions; the known-population-SD assumption is required for z.')
        else:teaching(False,[],None)
        save_record(10,demo,f'One-sample {kind}-test','Test a population mean',{'statistic':r['statistic'],'p-value':r['p'],'standard error':r['se'],'degrees of freedom':r['df']},img)


def two_sample_week(demo):
    independent_tab,paired_tab=st.tabs(['Independent samples: Welch t-test','Paired measurements: before and after'])
    with independent_tab:
        directions(demo,'Two independent classes have different sample averages. Is there evidence of a difference in the two population means?')
        defaults=(74.,12.,25,68.,9.,28) if demo else (82.,11.,23,77.,10.,26)
        labels=['Group 1 mean','Group 1 standard deviation','Group 1 sample size','Group 2 mean','Group 2 standard deviation','Group 2 sample size']
        v=[]
        c1,c2=st.columns(2)
        for i,lab in enumerate(labels):
            with (c1 if i<3 else c2):v.append(number(lab,defaults[i],f'11welch{demo}{i}',2 if i in (2,5) else .1 if i in (1,4) else -10000,10000,1 if i in (2,5) else 1.))
        m1,s1,n1,m2,s2,n2=v; n1=int(n1);n2=int(n2)
        r=welch_summary(m1,s1,n1,m2,s2,n2)
        st.caption('Compare two independent sample averages. The calculation accounts for the sizes and variation of both groups.')
        with st.expander('View the two-sample test formula',expanded=False):
            st.latex(r't=\frac{\bar x_1-\bar x_2}{\sqrt{s_1^2/n_1+s_2^2/n_2}}')
        definitions([('x̄₁, x̄₂','Sample means of the two independent groups.'),('s₁, s₂','Sample standard deviations of each group.'),('n₁, n₂','Number of independent observations in each group.'),('Welch degrees of freedom','Uses the group sample sizes and variances; may not be a whole number.'),('p-value','Two-sided tail probability from the corresponding t-distribution.')])
        result('Difference between sample means',r['difference']);result('t-statistic',r['t']);result('Welch degrees of freedom',r['df']);result('p-value',r['p'],decimals=6)
        fig,ax=plt.subplots(figsize=(8,4));ax.bar(['Group 1','Group 2'],[m1,m2]);ax.set(xlabel='Independent groups',ylabel='Sample mean (score units)',title='Compare sample means (not raw distributions)')
        img=chart(fig,11,'Independent_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'Difference = {m1:g} − {m2:g} = {r["difference"]:.3f}.',f'Standard error = √({s1:g}²/{n1} + {s2:g}²/{n2}) = {r["se"]:.3f}.',f't = {r["difference"]:.3f}/{r["se"]:.3f} = {r["t"]:.3f}.',f'Welch degrees of freedom = {r["df"]:.2f}. Two-sided p = {r["p"]:.5f}.'],
                 'Compare the p-value to the significance level and report whether the data provide evidence of a difference. Do not assume that the groups are paired or that their variances are equal.',
                 'Two independent groups, appropriate distributional conditions; small or nonrepresentative samples can limit inference.')
        else:teaching(False,[],None)
        save_record(11,demo,'Welch independent t-test','Compare two independent groups',{'difference':r['difference'],'t':r['t'],'df':r['df'],'p':r['p']},img)
    with paired_tab:
        directions(demo,'The SAME participants have before and after scores. Are the average changes different from zero?')
        default_b='61, 64, 67, 70, 73, 74, 77, 81' if demo else '50, 54, 58, 61, 65, 67, 69, 72'
        default_a='63, 68, 66, 76, 75, 80, 81, 84' if demo else '53, 55, 63, 65, 66, 71, 73, 75'
        b=st.text_input('Before scores, separated by commas',default_b,key=f'11before{demo}')
        a=st.text_input('After scores in SAME participant order',default_a,key=f'11after{demo}')
        try:before=[float(x.strip()) for x in b.split(',') if x.strip()];after=[float(x.strip()) for x in a.split(',') if x.strip()]
        except ValueError:st.error('Enter only numerical scores separated by commas.');return
        r=paired_summary(before,after)
        df=pd.DataFrame({'Participant':range(1,len(before)+1),'Before':before,'After':after,'Change (after minus before)':r['differences']})
        st.dataframe(df,hide_index=True,use_container_width=True)
        st.caption('A paired test asks whether the average before-and-after change differs from zero.')
        with st.expander('View the mathematical formula',expanded=False): st.latex(r't=\frac{\bar d}{s_d/\sqrt n},\qquad df=n-1')
        definitions([('dᵢ','After score minus before score for participant i.'),('d̄','Average of all paired changes.'),('s_d','Sample standard deviation of the paired changes.'),('n','Number of complete before-and-after pairs.'),('df','Number of pairs minus one.')])
        result('Mean change',r['difference']);result('t-statistic',r['t']);result('Degrees of freedom',r['df']);result('p-value',r['p'],decimals=6)
        fig,ax=plt.subplots(figsize=(8,4));ax.plot(range(1,len(before)+1),before,'o-',label='Before scores');ax.plot(range(1,len(after)+1),after,'o-',label='After scores');ax.set(xlabel='Participant number',ylabel='Score',title='Matched measurements for each participant');ax.legend()
        img=chart(fig,11,'Paired_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'Pair each person’s before and after scores, then calculate after minus before.',f'The mean paired change is {r["difference"]:.3f}.',f't = mean change / (SD of differences / √{len(before)}) = {r["t"]:.3f}.',f'With {len(before)-1} degrees of freedom, p = {r["p"]:.5f}.'],
                 'A paired test studies average within-person change, not two unrelated groups. A significant result provides evidence of a nonzero population mean change.',
                 'Differences are approximately normal for small samples, and participant pairs are independent of one another.')
        else:teaching(False,[],None)
        save_record(11,demo,'Paired t-test','Before-and-after scores',{'mean change':r['difference'],'t':r['t'],'df':r['df'],'p':r['p']},img)


def anova_quality_week(demo):
    t1,t2=st.tabs(['ANOVA: compare three means','Quality control: monitor a process'])
    with t1:
        directions(demo,'Three classes have different sample scores. Do the data provide evidence that at least one POPULATION mean differs?')
        defaults={'Class A':[4,5,6],'Class B':[6,7,8],'Class C':[8,9,10]} if demo else {'Class A':[11,13,14,12],'Class B':[15,16,14,17],'Class C':[18,19,17,20]}
        values={}
        st.caption('Edit the comma-separated observations in each class. Each row represents a group.')
        for label,items in defaults.items():
            raw=st.text_input(f'{label} scores',','.join(map(str,items)),key=f'14anova{demo}{label}')
            try:values[label]=[float(x.strip()) for x in raw.split(',') if x.strip()]
            except ValueError:st.error('Use comma-separated numbers.');return
        r=anova_groups(values)
        st.caption('ANOVA compares differences between group averages with the variation within each group.')
        with st.expander('View the mathematical formula',expanded=False): st.latex(r'F=\frac{MS_{\mathrm{between}}}{MS_{\mathrm{within}}}')
        definitions([('Between-group variation','Differences between each group mean and the grand mean.'),('Within-group variation','Differences among observations in the same group.'),('Mean square','Sum of squares divided by corresponding degrees of freedom.'),('F','Ratio of between-group to within-group mean squares.'),('p-value','Right-tail probability from an F-distribution under equal population means.')])
        results=pd.DataFrame({'Group':list(r['means']),'Sample mean':list(r['means'].values())})
        st.dataframe(results.round(3),hide_index=True)
        result('F-statistic',r['F']);result('p-value',r['p'],decimals=6)
        st.caption(f'Degrees of freedom: between groups {r["df_between"]}; within groups {r["df_within"]}.')
        fig,ax=plt.subplots(figsize=(8,4));ax.boxplot(list(values.values()),labels=list(values.keys()));ax.set(xlabel='Class',ylabel='Observed scores',title='Compare observed distributions across three classes')
        img=chart(fig,14,'ANOVA_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'Calculate each group mean and the grand mean ({r["grand_mean"]:.3f}).',f'Between-group mean square = {r["ms_between"]:.3f}. Within-group mean square = {r["ms_within"]:.3f}.',f'F = {r["ms_between"]:.3f} / {r["ms_within"]:.3f} = {r["F"]:.3f}.',f'Use the F-distribution with df = ({r["df_between"]}, {r["df_within"]}) to obtain p = {r["p"]:.5f}.'],
            'A small p-value suggests at least one group mean differs. The ANOVA test alone does not identify which specific groups differ.',
            'Independent observations, approximately normal within-group residuals and sufficiently similar variances for this introductory one-way ANOVA.')
        else:teaching(False,[],None)
        save_record(14,demo,'One-way ANOVA','Compare three class means',{'F':r['F'],'p':r['p'],'df1':r['df_between'],'df2':r['df_within']},img)
    with t2:
        directions(demo,'A factory measures one dimension repeatedly over time. Which observations are outside an illustrative control band calculated from baseline data?')
        fac=pd.read_csv(ROOT/'data'/('factory_demo.csv' if demo else 'factory_assignment.csv'))
        col='diameter_mm'
        n=int(st.slider('Baseline observations used to set the limits',10,35,25 if demo else 20,key=f'14basen{demo}'))
        data=fac[col].to_numpy(dtype=float);base=data[:n];mean=float(base.mean());sd=float(base.std(ddof=1));upper=mean+3*sd;lower=mean-3*sd;flags=(data>upper)|(data<lower)
        st.caption('The demonstration draws boundaries three standard deviations above and below the baseline average.')
        with st.expander('View the mathematical formula',expanded=False): st.latex(r'\text{Illustrative limits}=\bar x\pm 3s')
        definitions([('Baseline mean','Average measurement of the first selected baseline observations.'),('s','Sample standard deviation estimated from the baseline.'),('Control limit','Statistical signal threshold for process variation, not a product specification.'),('3s','An illustrative three-standard-deviation band. Industrial individuals charts may use moving ranges and other methods.')])
        result('Lower control limit (mm)',lower);result('Upper control limit (mm)',upper);result('Observations outside limits',int(flags.sum()))
        fig,ax=plt.subplots(figsize=(8,4));ax.plot(np.arange(1,len(data)+1),data,'o-',markersize=3,label='Measured diameter');ax.axhline(mean,label='Baseline mean');ax.axhline(lower,ls='--',label='Lower control limit');ax.axhline(upper,ls='--',label='Upper control limit');ax.axvline(n+.5,ls=':',label='End of baseline')
        ax.set(xlabel='Observation order',ylabel='Diameter (mm)',title='Manufacturing measurements and illustrative control limits');ax.legend(fontsize=8)
        img=chart(fig,14,'Control_Chart_'+('Demo' if demo else 'Assignment'))
        if demo:teaching(True,[f'Use the first {n} measurements to estimate the baseline mean {mean:.3f} mm.',f'Baseline sample SD is {sd:.3f} mm.',f'Set illustrative limits to {mean:.3f} ± 3({sd:.3f}), giving [{lower:.3f}, {upper:.3f}] mm.',f'Count {int(flags.sum())} observations outside the limits.'],
            'Points outside a control band suggest potential special-cause variation and warrant investigation. They do not automatically mean that products are defective.',
            'The displayed mean ± 3 sample SD rule is for instruction, not a certified industrial individuals control-chart design.')
        else:teaching(False,[],None)
        save_record(14,demo,'Statistical quality control','Monitor production variability',{'baseline mean':mean,'lower limit':lower,'upper limit':upper,'outside count':int(flags.sum())},img)


WEEK_LABS={3:probability_week,4:bayes_week,5:distribution_week,6:continuous_week,7:sampling_week,9:interval_week,10:test_week,11:two_sample_week,14:anova_quality_week}

def show_question_lab(week,track):
    if week not in WEEK_LABS:raise ValueError(f'No guided problem registered for week {week}.')
    st.session_state['week']=week
    st.session_state['activity']=track
    st.session_state['_interpret_counter']=0
    demo=(track=='demo')
    WEEK_LABS[week](demo)
    if not demo:
        st.markdown('### Friday group presentation')
        st.write('Your instructor assigns the dataset or scenario and confirms which groups present this Friday. All students complete the independent activity.')
        st.write('Prepare three short slides: 1. Your question and inputs; 2. Calculations and chart; 3. Your own interpretation, assumptions, and limitations.')
        st.caption('Record your answers and explanation in My Notebook.')
