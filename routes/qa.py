from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.question import Question
from models.answer import Answer
from models.tag import Tag

qa_bp = Blueprint('qa', __name__)


@qa_bp.route('/home', methods=['GET'])
def list_questions():
    q = request.args.get('q', '')
    tag = request.args.get('tag', '')

    query = Question.query
    if q:
        query = query.filter((Question.title.ilike(f"%{q}%")) | (Question.body.ilike(f"%{q}%")))
    if tag:
        query = query.join(Question.tags).filter(Tag.name == tag)

    questions = query.order_by(Question.created_at.desc()).all()
    return jsonify([question.to_dict() for question in questions])


@qa_bp.route('/questions', methods=['POST'])
@jwt_required()
def post_question():
    user_id = get_jwt_identity()

    data = request.get_json() or {}
    title = data.get('title')
    body = data.get('body')
    tags = data.get('tags', [])

    if not title or not body:
        return jsonify({'error': 'title and body required'}), 400

    q = Question(title=title, body=body, user_id=user_id)
    if tags:
        for tag_name in tags:
            tag = Tag.query.filter_by(name=tag_name).first()
            if not tag:
                tag = Tag(name=tag_name)
                db.session.add(tag)
            q.tags.append(tag)

    db.session.add(q)
    db.session.commit()
    return jsonify(q.to_dict()), 201


@qa_bp.route('/questions/<int:question_id>', methods=['GET'])
def get_question(question_id):
    q = Question.query.get_or_404(question_id)
    return jsonify(q.to_dict())


@qa_bp.route('/questions/<int:question_id>/answers', methods=['POST'])
@jwt_required()
def post_answer(question_id):
    user_id = get_jwt_identity()

    data = request.get_json() or {}
    body = data.get('body')
    if not body:
        return jsonify({'error': 'body required'}), 400

    answer = Answer(body=body, user_id=user_id, question_id=question_id)
    db.session.add(answer)
    db.session.commit()
    return jsonify(answer.to_dict()), 201


@qa_bp.route('/answers/<int:answer_id>/upvote', methods=['POST'])
@jwt_required()
def upvote(answer_id):
    _ = get_jwt_identity()

    a = Answer.query.get_or_404(answer_id)
    a.upvotes = (a.upvotes or 0) + 1
    db.session.commit()
    return jsonify({'message': 'upvoted', 'upvotes': a.upvotes})
