"""Plain-language independent Friday questions for probability and distributions.

Each question can be completed directly without navigating the Wednesday steps.
Questions retain their own notes/results when the student switches questions.
"""
from __future__ import annotations
import hashlib
import json
import math
from scipy import stats
import streamlit as st

# A: situation we want to investigate; B: new observation or evidence.
# The third given is the OVERALL probability of B, as in the lecture slides.
BAYES_QUESTIONS = [
    dict(title='Email spam', a='An email is spam', b='The email contains the word “discount”',
         prior=.20, likelihood=.60, evidence=.30,
         question='If an email contains “discount”, what is the probability that it is spam?'),
    dict(title='Study sessions', a='A student attended a study session', b='The student passed the exam',
         prior=.30, likelihood=.70, evidence=.40,
         question='If a student passed the exam, what is the probability that they attended a study session?'),
    dict(title='Quality inspection', a='A product is defective', b='The product is flagged by an inspection',
         prior=.10, likelihood=.80, evidence=.20,
         question='If a product is flagged, what is the probability that it is defective?'),
    dict(title='Weather forecast', a='It rains today', b='A rain alert is issued',
         prior=.25, likelihood=.80, evidence=.40,
         question='If a rain alert is issued, what is the probability that it rains?'),
    dict(title='Campus library', a='A student uses the library weekly', b='The student studies on Sunday',
         prior=.40, likelihood=.60, evidence=.50,
         question='If a student studies on Sunday, what is the probability that they use the library weekly?'),
    dict(title='Bus delays', a='The bus is delayed', b='The transit app issues a delay warning',
         prior=.15, likelihood=.80, evidence=.30,
         question='If the app issues a delay warning, what is the probability that the bus is delayed?'),
]

# Exactly/at least/at most are deliberately mixed so each student can explain
# the correct event, parameters, formula, numerical answer and meaning.
COUNT_QUESTIONS = [
    dict(title='Free throws', model='Binomial', n=10,p=.70,k=7,tail='Exactly',
         question='A player has a 70% chance of making each independent free throw. In 10 attempts, what is the probability of making exactly 7?'),
    dict(title='Quiz answers', model='Binomial', n=8,p=.75,k=6,tail='At least',
         question='A student has a 75% chance of answering each independent question correctly. Out of 8 questions, what is the probability of at least 6 correct answers?'),
    dict(title='Online purchases', model='Binomial', n=12,p=.30,k=5,tail='At most',
         question='Each of 12 independent website visitors has a 30% chance of making a purchase. What is the probability that at most 5 visitors purchase?'),
    dict(title='Phone calls', model='Poisson', lam=3.,k=2,tail='Exactly',interval='one hour',
         question='A help desk receives an average of 3 calls per hour. Assuming a steady independent arrival process, what is the probability of exactly 2 calls in one hour?'),
    dict(title='Cafe arrivals', model='Poisson', lam=5.,k=4,tail='At least',interval='ten minutes',
         question='A campus cafe receives an average of 5 customers every ten minutes. Assuming a steady independent arrival process, what is the probability of at least 4 arrivals in ten minutes?'),
    dict(title='Bicycle rentals', model='Poisson', lam=2.,k=3,tail='At most',interval='thirty minutes',
         question='A bicycle station averages 2 rentals every thirty minutes. Assuming a steady independent arrival process, what is the probability of at most 3 rentals in thirty minutes?'),
]

CONTINUOUS_QUESTIONS = [
    dict(title='Exam scores', model='Normal',mu=75.,sd=10.,x=85.,
         question='Exam scores are approximately normal with mean 75 and standard deviation 10. What proportion of students score 85 or below?'),
    dict(title='Package weights', model='Normal',mu=500.,sd=25.,x=525.,
         question='Package weights are approximately normal with mean 500 g and standard deviation 25 g. What proportion weigh 525 g or below?'),
    dict(title='Manufacturing measurements', model='Normal',mu=20.,sd=2.,x=23.,
         question='A machine produces measurements that are approximately normal with mean 20 mm and standard deviation 2 mm. What proportion measure 23 mm or below?'),
    dict(title='Next message',model='Exponential',rate=.25,t=4.,
         question='Messages arrive independently at a steady average rate of 0.25 per minute. What is the probability of waiting more than 4 minutes for the next message?'),
    dict(title='Next customer',model='Exponential',rate=.50,t=3.,
         question='Customers arrive independently at a steady average rate of 0.5 per minute. What is the probability of waiting more than 3 minutes for the next customer?'),
    dict(title='Next service request',model='Exponential',rate=.10,t=8.,
         question='Service requests arrive independently at a steady average rate of 0.1 per minute. What is the probability of waiting more than 8 minutes for the next request?'),
]


def bayes_probability(prior:float, likelihood:float, overall:float):
    """Slide-form Bayes: P(A|B) = P(B|A)P(A)/P(B), with consistency checks."""
    if not (0 <= prior <= 1 and 0 <= likelihood <= 1 and 0 < overall <= 1):
        raise ValueError('Probabilities must be between 0 and 1, with P(B) greater than zero.')
    overlap=prior*likelihood
    # A and not-A partition the sample space; provided probabilities must be possible.
    if overall+1e-10 < overlap or overall-1e-10 > overlap+1-prior:
        raise ValueError('The given probabilities do not fit together. Check P(A), P(B | A), and P(B).')
    return overlap/overall


def _save(week,index,item,results,formula,explanation,parameters):
    # All six questions must coexist in the notebook, even if answered in any order.
    signature=json.dumps([week,index,parameters],sort_keys=True,default=str)
    identifier=hashlib.sha256(signature.encode()).hexdigest()[:16]
    st.session_state.setdefault(f'group_evidence_{week}',{})[identifier]={
        'question':f'Question {index+1}: {item["title"]}',
        'step':1,'step_title':item['question'],
        'results':results,'formula':formula,
        'interpretation_hint':explanation,'variable':'Probability question',
        'dataset':'Given scenario', 'scenario':item['question']}
    return identifier


def _question_selector(week,questions):
    labels=[f'{i+1}. {question["title"]}' for i,question in enumerate(questions)]
    selected=st.selectbox('Choose a question',list(range(len(questions))),
                          format_func=lambda index:labels[index],key=f'friday_question_{week}')
    item=questions[selected]
    st.markdown(f'#### Question {selected+1}: {item["title"]}')
    st.write(item['question'])
    return selected,item


def _bayes_group():
    week=4
    st.write('Work on any of the six questions. Read the given probabilities, use the formula from class, and explain the answer in everyday words.')
    index,item=_question_selector(week,BAYES_QUESTIONS)
    st.write(f'**Let A:** {item["a"]}.  **Let B:** {item["b"]}.')
    st.write(f'**Given:** P(A) = {item["prior"]:.2f}; P(B | A) = {item["likelihood"]:.2f}; P(B) = {item["evidence"]:.2f}.')
    st.caption('Enter the given values as decimals. For example, enter 0.20 for 20%.')
    key=f'g4_q{index}'
    a=st.number_input('P(A) — starting probability',min_value=0.0,max_value=1.0,value=float(item['prior']),step=.01,key=f'{key}_prior')
    b_given_a=st.number_input('P(B | A) — probability of B when A is true',min_value=0.0,max_value=1.0,value=float(item['likelihood']),step=.01,key=f'{key}_likelihood')
    b=st.number_input('P(B) — overall probability of B',min_value=0.0,max_value=1.0,value=float(item['evidence']),step=.01,key=f'{key}_overall')
    if st.button('Calculate using Bayes’ theorem',type='primary',key=f'{key}_run'):
        try: result=bayes_probability(a,b_given_a,b)
        except ValueError as error:
            st.warning(str(error));return
        st.latex(r'P(A\mid B)=\frac{P(B\mid A)\,P(A)}{P(B)}')
        st.write(f'**Substitute:** ({b_given_a:.2f} × {a:.2f}) ÷ {b:.2f} = **{result:.4f}**')
        st.success(f'**Answer: {result:.1%}.**')
        explanation=f'Before observing B, P(A) was {a:.1%}. After observing B, P(A | B) is {result:.1%}. This is the updated probability, not a certainty.'
        st.info('**Meaning:** '+explanation)
        _save(week,index,item,{'P(A)':round(a,4),'P(B | A)':round(b_given_a,4),'P(B)':round(b,4),
                              'P(A | B)':round(result,6)},
              'P(A | B) = P(B | A) × P(A) / P(B)',explanation,[a,b_given_a,b])
        st.success('Saved to the group notebook. Choose another question whenever you wish.')


def _count_group():
    week=5
    st.write('Each question is independent. Identify the correct distribution, state its parameters and formula, calculate, and explain what the probability means.')
    index,item=_question_selector(week,COUNT_QUESTIONS)
    key=f'g5_q{index}'
    choice=st.selectbox('Which model fits this question?', ['Choose a model','Binomial','Poisson'], key=f'{key}_model')
    if choice=='Choose a model':
        st.info('Choose Binomial or Poisson before calculating.');return
    if choice != item['model']:
        st.warning('Check the question again: is there a fixed number of independent yes/no attempts, or are you counting events in a time interval?')
        return
    st.success(f'Correct model: {choice}. Now enter the parameters and calculate.')
    if choice=='Binomial':
        n=st.number_input('n — number of attempts',min_value=1,max_value=1000,value=int(item['n']),key=f'{key}_n')
        p=st.number_input('p — chance of success on each attempt',min_value=0.0,max_value=1.0,value=float(item['p']),step=.01,key=f'{key}_p')
        k=st.number_input('k — target number of successes',min_value=0,max_value=int(n),value=min(int(item['k']),int(n)),key=f'{key}_k')
        parameters=[int(n),float(p),int(k)]
    else:
        lam=st.number_input('λ — average events in the stated interval',min_value=.01,max_value=1000.0,value=float(item['lam']),step=.1,key=f'{key}_lambda')
        k=st.number_input('k — target number of events',min_value=0,max_value=1000,value=int(item['k']),key=f'{key}_k')
        parameters=[float(lam),int(k)]
    st.write(f'**Asked for:** {item["tail"].lower()} {k} {"successes" if choice=="Binomial" else "events"}.')
    if st.button('Calculate and explain this question',type='primary',key=f'{key}_run'):
        if choice=='Binomial':
            result={'Exactly':stats.binom.pmf,'At most':stats.binom.cdf,'At least':lambda x,n,p:stats.binom.sf(x-1,n,p)}[item['tail']](k,n,p)
            st.latex(r'P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}')
            if item['tail']=='At least':st.latex(r'P(X\geq k)=1-P(X\leq k-1)')
            if item['tail']=='At most':st.latex(r'P(X\leq k)=\sum_{j=0}^{k}P(X=j)')
            st.write(f'**Parameters:** n = {n} attempts, p = {p:.2f}, k = {k} successes.')
            meaning=f'With {n} independent attempts and success chance {p:.0%} each time, the probability of {item["tail"].lower()} {k} successes is {result:.1%}.'
            results={'Model':'Binomial','n':n,'p':p,'k':k,'Event':item['tail'],'Probability':round(float(result),6)}
            formula='P(X=k) = C(n,k) p^k (1-p)^(n-k)';
        else:
            result={'Exactly':stats.poisson.pmf,'At most':stats.poisson.cdf,'At least':lambda x,rate:stats.poisson.sf(x-1,rate)}[item['tail']](k,lam)
            st.latex(r'P(X=k)=\frac{e^{-\lambda}\lambda^k}{k!}')
            if item['tail']=='At least':st.latex(r'P(X\geq k)=1-P(X\leq k-1)')
            if item['tail']=='At most':st.latex(r'P(X\leq k)=\sum_{j=0}^{k}P(X=j)')
            st.write(f'**Parameters:** λ = {lam:.2f} events per {item["interval"]}, k = {k} events.')
            meaning=f'At an average of {lam:g} events per {item["interval"]}, the probability of {item["tail"].lower()} {k} events during that interval is {result:.1%}, assuming a suitable Poisson process.'
            results={'Model':'Poisson','λ':lam,'k':k,'Event':item['tail'],'Probability':round(float(result),6)}
            formula='P(X=k) = exp(-λ) λ^k/k!'
        st.success(f'**Probability: {result:.4f} ({result:.1%}).**')
        st.info('**What this means:** '+meaning)
        _save(week,index,item,results,formula,meaning,parameters)
        st.success('Result saved to the group notebook. You can work on another question now.')


def _continuous_group():
    week=6
    st.write('Work on any of these six questions. Identify the normal or exponential distribution, its parameters, the formula and the meaning of your answer.')
    index,item=_question_selector(week,CONTINUOUS_QUESTIONS)
    key=f'g6_q{index}'
    choice=st.selectbox('Which distribution fits this question?', ['Choose a model','Normal','Exponential'],key=f'{key}_model')
    if choice=='Choose a model':
        st.info('Choose the distribution before calculating.');return
    if choice!=item['model']:
        st.warning('Normal describes suitable bell-shaped measurements; exponential describes waiting time until the next arrival at a steady rate.');return
    if choice=='Normal':
        mu=st.number_input('μ — mean',value=float(item['mu']),key=f'{key}_mean')
        sd=st.number_input('σ — standard deviation',min_value=.001,value=float(item['sd']),key=f'{key}_sd')
        x=st.number_input('x — threshold value',value=float(item['x']),key=f'{key}_threshold')
        params=[mu,sd,x]
    else:
        rate=st.number_input('λ — average events per minute',min_value=.001,value=float(item['rate']),key=f'{key}_rate')
        t=st.number_input('t — waiting time in minutes',min_value=0.,value=float(item['t']),key=f'{key}_wait')
        params=[rate,t]
    if st.button('Calculate and explain this question',type='primary',key=f'{key}_run'):
        if choice=='Normal':
            z=(x-mu)/sd;ans=stats.norm.cdf(z)
            st.latex(r'z=\frac{x-\mu}{\sigma}')
            st.write(f'**Calculate z:** ({x:g} − {mu:g}) ÷ {sd:g} = {z:.3f}.')
            st.write(f'**Probability:** P(X ≤ {x:g}) = {ans:.4f} ({ans:.1%}).')
            meaning=f'About {ans:.1%} of measurements are expected to be at or below {x:g}, if the stated normal distribution is appropriate.'
            results={'Model':'Normal','μ':mu,'σ':sd,'x':x,'z':round(z,4),'P(X≤x)':round(float(ans),6)}
            formula='z = (x-μ)/σ; P(X≤x) = Φ(z)'
        else:
            ans=math.exp(-rate*t)
            st.latex(r'P(T>t)=e^{-\lambda t}')
            st.write(f'**Substitute:** exp(−{rate:g} × {t:g}) = {ans:.4f} ({ans:.1%}).')
            meaning=f'There is a {ans:.1%} chance of waiting longer than {t:g} minutes for the next arrival under the stated steady-arrival assumption.'
            results={'Model':'Exponential','λ':rate,'t':t,'P(T>t)':round(float(ans),6)}
            formula='P(T>t) = exp(-λt)'
        st.success('**Answer:** '+meaning)
        _save(week,index,item,results,formula,meaning,params)
        st.success('Saved to the group notebook.')


def friday_probability_workspace(week):
    """Independent Friday question calculators for weeks 4–6."""
    if week==4:_bayes_group()
    elif week==5:_count_group()
    elif week==6:_continuous_group()
    else:raise ValueError('No probability group worksheet for this week.')
