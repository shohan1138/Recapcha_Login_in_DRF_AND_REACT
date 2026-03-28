import { useState } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import api from '../api/axios';

export default function VerifyOTP() {
  const navigate = useNavigate();
  const location = useLocation();
  const email = location.state?.email || '';

  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);
  const [resending, setResending] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      await api.post('/verify-otp/', { email, code });
      setSuccess('Email verified! Redirecting to login...');
      setTimeout(() => navigate('/login'), 1500);
    } catch (err) {
      const data = err.response?.data;
      setError(data?.error || 'Invalid or expired code.');
    } finally {
      setLoading(false);
    }
  };

  const handleResend = async () => {
    setResending(true);
    setError('');
    setSuccess('');
    try {
      await api.post('/resend-otp/', { email });
      setSuccess('New code sent! Check your email.');
    } catch (err) {
      setError('Could not resend code. Try again.');
    } finally {
      setResending(false);
    }
  };

  return (
    <div className="page-center">
      <div className="card">
        <h1>Verify your email</h1>
        <p className="subtitle">
          We sent a 6-digit code to <strong>{email}</strong>
        </p>

        {error && <div className="alert error">{error}</div>}
        {success && <div className="alert success">{success}</div>}

        <form onSubmit={handleSubmit}>
          <label>Verification code</label>
          <input
            type="text"
            placeholder="Enter 6-digit code"
            maxLength={6}
            value={code}
            onChange={(e) => { setCode(e.target.value); setError(''); }}
            required
            style={{ letterSpacing: '0.3em', fontSize: '1.2rem', textAlign: 'center' }}
          />

          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Verifying...' : 'Verify'}
          </button>
        </form>

        <p className="footer-link">
          Didn't get the code?{' '}
          <button className="btn-link" onClick={handleResend} disabled={resending}>
            {resending ? 'Sending...' : 'Resend'}
          </button>
        </p>

        <p className="footer-link">
          <Link to="/register">← Back to register</Link>
        </p>
      </div>
    </div>
  );
}
