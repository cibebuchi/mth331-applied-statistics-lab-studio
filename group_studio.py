"""Friday applied-statistics group investigations and complete PowerPoint exports.

The instructor creates and assigns groups, outside this app. This module defines
work parts, saves evidence in the student's browser session and exports files.
"""
from __future__ import annotations
import base64
from collections import defaultdict
import io
import json
import re
import zipfile
import streamlit as st
from guided_studio import guided_lab, EXAMPLES
from lessons import WEEKS
from visual_studio import nice

# Research briefs are intentionally short: one shared question, a few tasks,
# and no A/B/C/D subtask menus.  The instructor decides who does what.
RESEARCH_QUESTIONS = {
 1: 'Are the numerical variables skewed, based on their means, medians and graphs? How do the numerical values vary across categories?',
 2: 'How do the typical values and spread of measurements differ between variables and categories?',
 3: 'How does experimental probability compare with theoretical probability as we repeat an experiment more times?',
 4: 'How does Bayes’ theorem update the probability of an event after we observe new evidence?',
 5: 'How do we choose between binomial and Poisson distributions and correctly interpret their probabilities?',
 6: 'When can we use a normal distribution for measurements or an exponential distribution for waiting times?',
 7: 'What happens to the distribution of sample averages when the sample size increases?',
 9: 'What does a confidence interval tell us about an unknown population mean, and how does confidence level affect its width?',
 10: 'Do the sample results provide evidence against a claimed population mean?',
 11: 'How do we compare measurements taken on the same subjects with measurements from independent groups?',
 12: 'Which numerical variables are associated with our chosen outcome, and do Pearson, Spearman and Kendall agree?',
 13: 'Which variables best predict our selected numerical outcome, and does multiple regression improve the results?',
 14: 'Are the differences in numerical averages across three or more groups statistically significant?',
}

# Each number is a research task, NOT a student-role assignment or separate tab.
# Keep prompts aligned with computations available in the existing guided labs.
RESEARCH_TASKS = {
 1: [
     'Introduce the selected dataset. State what each row represents, the number of observations, and which variables are categorical or numerical.',
     'For **each numerical variable**, calculate its mean and median. Compare them and use the distribution to discuss possible left skew, right skew or approximate symmetry.',
     'Show how the numerical variables are distributed across categories. Use clear graphs and describe the differences.',
     'Choose a categorical variable and compare numerical values across its groups using side-by-side boxplots. Explain differences in medians, spread and possible outliers.'
 ],
 2: [
     'Introduce the dataset and select numerical measurements to study.',
     'Calculate the mean, median, mode, range and standard deviation for each selected variable.',
     'Compare the numerical variables and, where appropriate, their distributions across categories using plots.',
     'Explain which values are more typical or more variable, and whether unusual observations affect the comparisons.'
 ],
 3: [
     'Find the theoretical probabilities for (a) heads on a fair coin, (b) an even number on a fair die, and (c) a number greater than four on a fair die.',
     'Simulate each experiment using 5, 100, 500, 1,000 and 2,000 trials. Record the experimental probabilities.',
     'Plot theoretical and experimental probabilities, compare the results as the number of trials increases, and explain the remaining differences.'
 ],
 4: [
     'Answer the **six short Bayes’ theorem questions** in Calculations and graphs. Each question gives P(A), P(B | A) and P(B), as in the lecture slides.',
     'For each question, define events A and B, write the formula P(A | B) = P(B | A) × P(A) / P(B), substitute the given values and calculate.',
     'Explain the result in plain language. Compare the starting probability (prior) with the updated probability after observing B.',
     'Conclude by explaining how Bayes’ theorem updates a probability when new evidence becomes available.'
 ],
 5: [
     'Answer **six everyday questions**: some need the binomial distribution and others need the Poisson distribution. Identify the correct model for each question before calculating.',
     'For each question, state what X counts, write the correct formula, identify n and p (binomial) or λ (Poisson), and identify the target count k.',
     'Calculate the requested probability and explain the answer in a sentence, including the meaning of “exactly”, “at least” or “at most”.',
     'Conclude by comparing the two distributions: when do we use each, what are the assumptions, and how are the formulas different?'
 ],
 6: [
     'Answer **six everyday questions** involving normal measurements and exponential waiting times. Identify the correct distribution for each.',
     'For each normal question, identify the mean and standard deviation, write the formula, calculate a z-score and find the requested probability.',
     'For each exponential question, identify the arrival rate and waiting time, calculate the probability and explain its meaning.',
     'Conclude by explaining when the normal and exponential distributions are appropriate and what assumptions they require.'
 ],
 7: [
     'Select a numerical variable and explain what the repeated-sampling investigation will show.',
     'Generate repeated samples with a smaller size, then with a larger size, and compare their sample-mean distributions.',
     'Repeat with a second variable or dataset, where available.',
     'Explain the central limit theorem and compare the observed standard errors with what you expected.'
 ],
 9: [
     'Introduce a numerical sample and identify the sample size, mean and standard deviation.',
     'Calculate and interpret 90%, 95% and 99% confidence intervals for the same population mean.',
     'Compare the interval widths and explain what the confidence levels and assumptions mean.'
 ],
 10: [
     'State two practical claims about population means and write their null and alternative hypotheses.',
     'Use an appropriate one-sample t test, or a z test when the population standard deviation is known, for each claim.',
     'Report the test statistic and p-value, explain the decisions, and compare statistical with practical importance.'
 ],
 11: [
     'Explain the difference between paired measurements and independent groups, using suitable data.',
     'Analyze a before-and-after question with a paired t test, and a separate two-group question with an independent-samples test.',
     'Compare the mean differences and conclusions, and explain why the study designs require different tests.'
 ],
 12: [
     'Choose a numerical outcome, other numerical variables, and a research question about their relationships.',
     'For each selected pair, calculate Pearson, Spearman and Kendall correlations.',
     'Present a labeled scatterplot with a line of best fit for each pair.',
     'Compare the associations and explain which variables are most strongly related without claiming causation.'
 ],
 13: [
     'Select a numerical outcome and candidate explanatory variables.',
     'Fit a simple linear regression for each candidate and explain the fitted line, R², MAE and RMSE.',
     'Fit a multiple linear regression using suitable predictors and report the same measures.',
     'Compare models, describe any improvement and discuss prediction limitations.'
 ],
 14: [
     'Choose a numerical outcome and a category with at least three groups.',
     'Report the observations and mean outcome within each group, and illustrate the differences.',
     'Perform one-way ANOVA, report F and the p-value, and explain your decision.',
     'Summarize assumptions and explain what ANOVA cannot establish about individual group pairs.'
 ],
}


def group_instruction(week):
    if week not in RESEARCH_TASKS:
        return st.info('This week is for revision. Use the earlier weekly labs and your saved results.')
    st.markdown('#### Key research question')
    st.write(RESEARCH_QUESTIONS[week])
    st.markdown('#### For your selected data or assigned examples, address the following:')
    tasks = RESEARCH_TASKS[week]
    st.markdown('\n'.join(f'{number}. {task}' for number, task in enumerate(tasks, 1)))
    st.markdown('#### Friday presentation')
    st.write('Introduce your dataset or scenario, show your calculations and any relevant labeled graphs, explain the findings in your own words, and end by answering the key research question. Mention any important limitations.')
    st.caption('Use Calculations and graphs to do the work, then Notebook and PowerPoint to record and download your results. The app does not submit to Canvas.')


def _slides(week,notes,results,figures,student_notes):
    from pptx import Presentation
    from pptx.util import Inches,Pt
    from pptx.dml.color import RGBColor
    prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
    def slide(title,lines):
        s=prs.slides.add_slide(prs.slide_layouts[6])
        heading=s.shapes.add_textbox(Inches(.6),Inches(.35),Inches(12),Inches(.8))
        h=heading.text_frame.paragraphs[0];h.text=str(title)[:115];h.font.size=Pt(28);h.font.bold=True;h.font.color.rgb=RGBColor(16,62,99)
        box=s.shapes.add_textbox(Inches(.8),Inches(1.35),Inches(11.8),Inches(5.6));box.text_frame.word_wrap=True
        for j,line in enumerate(lines):
            p=box.text_frame.paragraphs[0] if j==0 else box.text_frame.add_paragraph();p.text=str(line)[:480];p.font.size=Pt(18);p.space_after=Pt(14)
        return s
    def note(k):return notes.get(k,'').strip() or '[Group must complete this explanation]'
    slide(f'MTH 331 · Week {week} · Friday Group Presentation',
          [WEEKS[week]['title'],'Group: '+(notes.get('group') or '[Enter group name]'),'Research question: '+note('question')])
    slide('Data, design, and research question',
          ['Dataset and observations: '+note('variables'),'Research question: '+note('question'),'Methods and assumptions: '+note('method')])
    entries_by_part=defaultdict(list)
    for rid,item in results.items():entries_by_part[item.get('question','Other question')].append((rid,item))
    for index,(part,entries) in enumerate(entries_by_part.items(),1):
        stats_lines=[]
        for rid,item in sorted(entries,key=lambda pair:pair[1].get('step',0)):
            if item.get('step_title'):
                stats_lines.append(f"Question: {item['step_title']}")
            if item.get('formula'):
                stats_lines.append(f"Formula: {item['formula']}")
            values=', '.join(f'{k}: {v}' for k,v in item.get('results',{}).items())
            if values:stats_lines.append(f"Result: {values}")
        own=[student_notes.get(rid,{}).get('interpretation','') for rid,_ in entries]
        own=[x for x in own if x.strip()]
        if not own:own=['[The group adds its own interpretation of these findings]']
        # Split long groups instead of creating overflowing textboxes.
        lines=stats_lines+[f'Group interpretation: {x}' for x in own]
        for block in range(0,max(len(lines),1),6):
            slide(f'Finding {index}: {part}',lines[block:block+6] or ['[Run and record this assigned analysis]'])
        charts=[(rid,figures[rid]) for rid,_ in entries if rid in figures]
        for chart_number,(rid,img) in enumerate(charts,1):
            s=prs.slides.add_slide(prs.slide_layouts[6])
            heading=s.shapes.add_textbox(Inches(.6),Inches(.35),Inches(12),Inches(.8))
            p=heading.text_frame.paragraphs[0];p.text=f'Finding {index}: figure {chart_number}';p.font.size=Pt(27);p.font.bold=True;p.font.color.rgb=RGBColor(16,62,99)
            hint=s.shapes.add_textbox(Inches(.8),Inches(1.1),Inches(11.5),Inches(.7))
            hint.text_frame.paragraphs[0].text=f'{part}: explain what the graph shows.'
            try:s.shapes.add_picture(io.BytesIO(img),Inches(2.0),Inches(1.9),width=Inches(9.3),height=Inches(4.9))
            except Exception:pass
    if not entries_by_part:
        slide('Group analysis and figures',['[Go to Tab 2. Complete each assigned question and export results.]'])
    slide('Compare evidence and conclude',
          ['Cross-question comparison: '+note('interpretation'),'Main conclusion: '+note('conclusion'),'Assumptions and limitations: '+note('limitation')])
    slide('Friday discussion', ['What did we learn? '+note('next'),'Be ready to explain the formulas and interpret all findings.','Prepared with MTH 331 Lab Studio · Created by Chibuike C. Ibebuchi, PhD · © 2027'])
    b=io.BytesIO();prs.save(b);return b.getvalue()


def _backup(week,notes,results,figures,student_notes):
    return {'week':week,'notes':notes,'results':results,'student_notes':student_notes,
            'figures':{rid:base64.b64encode(image).decode('ascii') for rid,image in figures.items()}}


def group_notebook(week):
    st.warning('Your work is stored in this browser session only. Download a backup before leaving. **Notebook and PowerPoint downloads do not submit to Canvas.**')
    labels=[('question','Research question'),('variables','Dataset, observations, variables and units'),
            ('method','Why we chose these formulas and tests'),('interpretation','Compare findings across parts'),
            ('conclusion','Answer to the research question'),('limitation','Assumptions, limitations and possible errors'),
            ('next','One question we would investigate next')]
    st.text_input('Group / presentation title',key=f'gn_group_{week}')
    # The question is already supplied in Tab 1; do not ask students to retype it.
    st.session_state.setdefault(f'gn_{week}_question', RESEARCH_QUESTIONS.get(week, ''))
    for field,label in labels:st.text_area(label,key=f'gn_{week}_{field}',height=80)
    notes={field:st.session_state.get(f'gn_{week}_{field}','') for field,_ in labels}
    notes['group']=st.session_state.get(f'gn_group_{week}','')
    results=st.session_state.get(f'group_evidence_{week}',{})
    figures=st.session_state.get(f'group_figures_{week}',{})
    if results:st.success(f'{len(results)} results saved for your group presentation.')
    else:st.info('Complete calculations in the second tab, then record your explanations here.')
    st.markdown('#### Interpret each saved piece of statistical evidence')
    if results:st.caption('The app saves calculations, but the group must explain what each result means and prepare its Friday presentation.')
    student_notes={}
    for rid,item in results.items():
        with st.expander(f"{item.get('question','Analysis')} · Step {item.get('step','')} · {item.get('variable','')}",expanded=False):
            st.write('**Calculation:** '+', '.join(f'{k}: {v}' for k,v in item.get('results',{}).items()))
            if item.get('formula'):st.write('**Formula:** '+item['formula'])
            st.write('**Explain this:** '+item.get('step_title',''))
            interpretation=st.text_area('Explain what this result means IN YOUR OWN WORDS',key=f'ginterp_{week}_{rid}',height=95)
            student_notes[rid]={'interpretation':interpretation}
    body=[f'# MTH 331 · Week {week} group notebook',f'## {WEEKS[week]["title"]}',f'Group: {notes["group"]}']
    for field,label in labels:body.extend([f'## {label}',notes[field] or '[Student explanation needed]'])
    body.append('## Group question evidence')
    for rid,item in results.items():
        body.extend([f"### {item.get('question')} · Step {item.get('step')}",item.get('step_title',''),
                     f"Dataset: {item.get('dataset','')} · Variable: {item.get('variable','')}"])
        if item.get('formula'):body.append('Formula: '+item['formula'])
        body.extend(f'- {k}: {v}' for k,v in item.get('results',{}).items())
        body.extend([f"Group explanation: {student_notes[rid]['interpretation'] or '[To be written]'}"])
    body.append('**Not a Canvas submission. Upload your own final work as instructed.**')
    st.download_button('Download group notebook (.md)','\n\n'.join(body).encode('utf-8'),file_name=f'MTH331_Week{week}_Group_Notebook.md',mime='text/markdown')
    backup=_backup(week,notes,results,figures,student_notes)
    st.download_button('Download restorable notebook + figure backup (.json)',json.dumps(backup,indent=2,default=str).encode('utf-8'),file_name=f'MTH331_Week{week}_Group_Backup.json',mime='application/json')
    try:
        pptx=_slides(week,notes,results,figures,student_notes)
        st.download_button('Download editable Friday PowerPoint (.pptx)',pptx,file_name=f'MTH331_Week{week}_Friday_Presentation.pptx',mime='application/vnd.openxmlformats-officedocument.presentationml.presentation')
    except ImportError:
        st.error('Please install python-pptx, listed in requirements.txt, to export PowerPoint.')
    if figures:
        zipbuf=io.BytesIO()
        with zipfile.ZipFile(zipbuf,'w',zipfile.ZIP_DEFLATED) as z:
            for i,(rid,img) in enumerate(figures.items(),1):z.writestr(f'Week{week}_Figure{i:02d}_{rid}.png',img)
        st.download_button('Download all group figures (.zip)',zipbuf.getvalue(),file_name=f'MTH331_Week{week}_All_Figures.zip',mime='application/zip')
    st.markdown('#### Restore previous work')
    upload=st.file_uploader('Restore a JSON group backup',type='json',key=f'grestore_{week}')
    if upload is not None and st.button('Restore this backup',key=f'grestorebtn_{week}'):
        try:
            parsed=json.load(upload)
            if parsed.get('week')!=week:st.error('This file belongs to a different instructional week.');return
            st.session_state[f'gn_group_{week}']=str(parsed.get('notes',{}).get('group',''))
            for field,_ in labels:st.session_state[f'gn_{week}_{field}']=str(parsed.get('notes',{}).get(field,''))
            raw=parsed.get('results',{})
            if not isinstance(raw,dict):raise ValueError('Bad results')
            st.session_state[f'group_evidence_{week}']=raw
            saved=parsed.get('student_notes',{})
            for rid,item in saved.items():
                st.session_state[f'ginterp_{week}_{rid}']=str(item.get('interpretation',''))
            encoded=parsed.get('figures',{})
            st.session_state[f'group_figures_{week}']={rid:base64.b64decode(b64,validate=True) for rid,b64 in encoded.items()}
            st.rerun()
        except (ValueError,TypeError,KeyError) as error:st.error(f'The backup could not be restored: {error}')


def group_page(week):
    first, second, third = st.tabs(['1 · Research question','2 · Calculations and graphs','3 · Notebook and PowerPoint'])
    with first:
        group_instruction(week)
    with second:
        if week == 1:
            from group_week1 import week1_group_workspace
            week1_group_workspace()
        elif week not in RESEARCH_TASKS:
            st.info('Revision week: use the previous labs and your saved results.')
        else:
            # No nested A/B/C/D choices: the same calculator handles the
            # questions, variables and scenarios available for this week.
            st.write('Choose the data or example you are investigating. Calculate, explain, and save the results you need for your research question.')
            if week in (4,5,6):
                from group_probability import friday_probability_workspace
                friday_probability_workspace(week)
            else:
                guided_lab(week, 'group')
    with third:
        group_notebook(week)
