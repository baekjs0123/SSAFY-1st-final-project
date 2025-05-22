export const initiateGoogleAuth = () => {
    const CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID;
    const REDIRECT_URI = encodeURIComponent('http://localhost:5173/google/callback');
    const SCOPE = encodeURIComponent('email profile');
    
    const authUrl = 
        `https://accounts.google.com/o/oauth2/v2/auth?` +
        `client_id=${CLIENT_ID}&` +
        `redirect_uri=${REDIRECT_URI}&` +
        `response_type=code&` +
        `scope=${SCOPE}&` +
        `access_type=offline&` +
        `prompt=consent`;
    
    window.location.href = authUrl;
};