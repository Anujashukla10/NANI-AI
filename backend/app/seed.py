from .database import Base,engine,SessionLocal
from .models import Practice
Base.metadata.create_all(bind=engine)
db=SessionLocal()
examples=[dict(slug='demo-turmeric-milk',practice_name='Turmeric milk (demo record)',region_community='To be researched',language='To be researched',cultural_background='Placeholder; replace with consented cultural research.',traditional_claim='Demo traditional claim only; not established fact.',ingredients='Turmeric; milk (demo)',intended_traditional_use='To be researched.',evidence_summary='No scientific evidence reviewed.',evidence_limitations='Demo only; no efficacy conclusion.',safety_concerns='Review pending; do not infer safety.',evidence_classification='insufficient',evidence_rationale='No reviewed sources attached.',review_status='unreviewed',reviewer='',story_consent='not_applicable',demo_record=True)]
for x in examples:
 if not db.query(Practice).filter_by(slug=x['slug']).first():db.add(Practice(**x))
db.commit();db.close();print('Demo record added; unreviewed.')
