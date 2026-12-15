from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response

from .models import Analysis
from .utils import extract_text_from_pdf, match_resume, llm_suggestions


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def analyze(request):
    resume = request.FILES.get('resume')
    jd = request.data.get('job_description', '').strip()

    if not resume or not jd:
        return Response({'error': 'Please upload a resume PDF and paste a job description.'}, status=400)
    if not resume.name.lower().endswith('.pdf'):
        return Response({'error': 'Only PDF resumes are supported.'}, status=400)

    try:
        resume_text = extract_text_from_pdf(resume)
    except Exception:
        return Response({'error': 'Could not read the PDF file.'}, status=400)
    if not resume_text:
        return Response({'error': 'No text found in the PDF (is it a scanned image?).'}, status=400)

    result = match_resume(resume_text, jd)
    result['suggestions'] = llm_suggestions(resume_text, jd, result['missing_skills'])

    Analysis.objects.create(resume_name=resume.name, job_description=jd,
                            match_score=result['match_score'], result=result)
    return Response(result)


@api_view(['GET'])
def history(request):
    items = Analysis.objects.all()[:10]
    return Response([{'id': a.id, 'resume_name': a.resume_name, 'match_score': a.match_score,
                      'created_at': a.created_at} for a in items])
