import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/axios';

export default function Home() {
  const { logout } = useAuth();
  const [userData, setUserData] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/home/')
      .then((res) => setUserData(res.data))
      .catch(() => setError('Could not load user data.'));
  }, []);

  return (
    <div className="page-center">
      <div className="card">
        <div className="home-header">
          <div className="avatar">
            {userData?.email?.[0]?.toUpperCase() || '?'}
          </div>
          <div>
            <h1 style={{ margin: 0 }}>
              {userData ? userData.message : 'Loading...'}
            </h1>
            <p className="subtitle" style={{ margin: 0 }}>
              {userData?.email || ''}
            </p>
          </div>
        </div>

        {error && <div className="alert error">{error}</div>}

        <div className="home-body">
          <div className="status-badge">
            ✅ Email verified
          </div>
          <div className="status-badge">
            ✅ CAPTCHA passed
          </div>
          <div className="status-badge">
            ✅ JWT authenticated
          </div>
        </div>

        <button className="btn-logout" onClick={logout}>
          Log out
        </button>
      </div>
    </div>
  );
}
