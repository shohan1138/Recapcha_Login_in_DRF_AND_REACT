import { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import api from '../api/axios';
import { useAuth } from '../context/AuthContext';

export default function Captcha() {
  const location = useLocation();
  const navigate = useNavigate();
  const { login } = useAuth();

  const captcha_token = location.state?.captcha_token;
  const captcha_image = location.state?.captcha_image;
  const expires_in_seconds = location.state?.expires_in_seconds || 120;

  const [answer, setAnswer] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [timeLeft, setTimeLeft] = useState(expires_in_seconds);

  // Redirect if someone lands here directly without a token
  useEffect(() => {
    if (!captcha_token) {
      navigate('/login');
    }
  }, [captcha_token, navigate]);

  // Countdown timer
  useEffect(() => {
    if (timeLeft <= 0) {
      navigate('/login', { state: { message: 'CAPTCHA expired. Please log in again.' } });
      return;
    }
    const timer = setInterval(() => setTimeLeft((t) => t - 1), 1000);
    return () => clearInterval(timer);
  }, [timeLeft, navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await api.post('/captcha/verify/', {
        captcha_token,
        answer: answer.trim().toLowerCase(),
      });
      login(res.data.access, res.data.refresh);
    } catch (err) {
      const data = err.response?.data;
      setError(data?.error || 'Wrong answer. Please try again.');
      setAnswer('');
    } finally {
      setLoading(false);
    }
  };

  const minutes = Math.floor(timeLeft / 60);
  const seconds = String(timeLeft % 60).padStart(2, '0');
  const isUrgent = timeLeft <= 30;

  return (
    <div className="page-center">
      <div className="card">
        <h1>One last step</h1>
        <p className="subtitle">What animal is in the picture?</p>

        {/* Timer */}
        <div className={`timer ${isUrgent ? 'urgent' : ''}`}>
          ⏱ {minutes}:{seconds}
        </div>

        {/* Animal image */}
        {captcha_image && (
          <div className="captcha-image-wrap">
            <img
              src={captcha_image}
              alt="What animal is this?"
              className="captcha-image"
            />
          </div>
        )}

        {error && <div className="alert error">{error}</div>}

        <form onSubmit={handleSubmit}>
          <label>Your answer</label>
          <input
            type="text"
            placeholder="Type the animal name..."
            value={answer}
            onChange={(e) => { setAnswer(e.target.value); setError(''); }}
            required
            autoFocus
          />

          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Checking...' : 'Submit answer'}
          </button>
        </form>

        <p className="footer-link" style={{ marginTop: '1rem', color: '#888', fontSize: '0.85rem' }}>
          Case doesn't matter — "Elephant" and "elephant" are both correct.
        </p>
      </div>
    </div>
  );
}
