"""Phase 4 academic core tests — database-free; every calculation covered."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
fail = []
def check(name, cond, detail=''):
    print('%-56s %s %s' % (name, 'OK' if cond else 'FAIL', detail))
    if not cond: fail.append(name)

from sg.academic_core import (DEFAULT_SCALE, grade_letter, grade_points, gpa, cgpa, rank,
                              free_slots, similarity, find_duplicate, estimate_difficulty,
                              warning_reasons, generate_questions)

# grading scale (default = historical scale, preserves records)
check('letter boundaries preserved (87.5 -> B)', grade_letter(87.5) == 'B')
check('letter A at 90', grade_letter(90) == 'A')
check('letter F below 50', grade_letter(49.9) == 'F')
check('letter 0/100 edges', grade_letter(0) == 'F' and grade_letter(100) == 'A')
custom = [{'min': 75, 'letter': 'A', 'points': 5.0}, {'min': 0, 'letter': 'C', 'points': 2.0}]
check('custom institutional scale honoured', grade_letter(80, custom) == 'A' and grade_letter(74, custom) == 'C')
check('custom points', grade_points(80, custom) == 5.0)
check('default points 90 -> 4.0, 65 -> 2.5', grade_points(90) == 4.0 and grade_points(65) == 2.5)

# GPA / CGPA
check('GPA of mixed subjects', gpa([92, 85, 72]) == round((4.0 + 3.5 + 3.0) / 3, 2))
check('GPA empty -> None', gpa([]) is None)
check('GPA with custom scale', gpa([80, 80], custom) == 5.0)
check('CGPA equal weights', cgpa([3.0, 4.0]) == 3.5)
check('CGPA weighted', cgpa([3.0, 4.0], [1, 3]) == 3.75)
check('CGPA empty -> None', cgpa([]) is None)

# ranking (competition ranks)
rows = [{'name': 'a', 'avg': 90}, {'name': 'b', 'avg': 90}, {'name': 'c', 'avg': 70}]
rk = rank(rows, 'avg')
check('rank ties share place, next skips', [r['rank'] for r in rk] == [1, 1, 3])
check('rank does not mutate input', rows[0].get('rank') is None)

# timetable free slots
occ = [{'day': 1, 'start': '08:00', 'end': '09:00'}, {'day': 1, 'start': '09:00', 'end': '10:00'},
       {'day': 2, 'start': '08:00', 'end': '09:00'}]
slots = free_slots(occ, 1, '08:00', '12:00', 60, 60)
check('free slots skip occupied hours', [s['start'] for s in slots] == ['10:00', '11:00'])
check('other days unaffected', [s['start'] for s in free_slots(occ, 2, '08:00', '10:00', 60, 60)] == ['09:00'])
check('overlap detection half-hour', free_slots([{'day': 1, 'start': '08:30', 'end': '09:30'}], 1, '08:00', '09:30', 30, 30) == [{'start': '08:00', 'end': '08:30'}])
check('overlapping slot excluded', free_slots([{'day': 1, 'start': '08:00', 'end': '08:40'}], 1, '08:00', '09:00', 30, 30) == [])
check('invalid inputs -> no suggestions', free_slots(occ, 1, 'x:00') == [] and free_slots(occ, 1, '10:00', '09:00') == [])

# duplicate detection
bank = [{'id': 1, 'question': 'What is the capital of France?'},
        {'id': 2, 'question': 'Name the largest planet in the solar system.'}]
check('exact duplicate found', find_duplicate('What is the capital of France ?', bank) == bank[0])
check('reordered words still duplicate', find_duplicate('what is the France capital of', bank, 0.85) == bank[0])
check('different question passes', find_duplicate('How far is the moon from earth?', bank) is None)
check('similarity bounds', 0 <= similarity('a b', 'b a') <= 1 and similarity('', 'x') == 0.0)

# difficulty heuristic (labelled heuristic, not AI)
check('short simple question -> easy', estimate_difficulty('What is 2 + 2?', ['4']) == 'easy')
long_q = ' '.join(['word'] * 50) + ' 2024 data'
check('long numeric question -> hard', estimate_difficulty(long_q, ['a', 'b']) == 'hard')

# academic warnings
check('warnings on weak avg + attendance + balance', len(warning_reasons(45.0, 70.0, 100.0)) == 3)
check('no warnings on healthy student', warning_reasons(85.0, 95.0, 0.0) == [])
check('warnings advisory wording', 'below' in warning_reasons(45.0, 95.0, 0.0)[0])

# AI question generation: honest without a provider
import sg.ai as AI
AI.ai_cfg = lambda: {}          # force "no provider" without touching settings files
AI.provider_ready = lambda: False
qs, err = generate_questions('Photosynthesis is the process by which plants convert light energy into chemical energy. '
                             'Chlorophyll absorbs light mainly in the blue and red spectra, reflecting green light.', count=3)
check('no provider -> honest refusal, nothing faked', qs is None and 'No AI provider' in (err or ''))
qs, err = generate_questions('too short')
check('too-short material refused', qs is None and 'paragraph' in (err or ''))

print('\n%s (%d failures)' % ('ALL PASS' if not fail else 'FAILURES: ' + ', '.join(fail), len(fail)))
sys.exit(1 if fail else 0)
