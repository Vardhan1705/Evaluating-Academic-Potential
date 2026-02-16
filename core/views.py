from django.http import HttpResponse
from django.shortcuts import render

def home(request):
    """Homepage that lists all available endpoints."""
    return HttpResponse("""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>EAP Project - Home</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
                line-height: 1.6;
                max-width: 800px;
                margin: 0 auto;
                padding: 2rem;
                color: #333;
                background-color: #f8fafc;
            }
            .container {
                background: white;
                padding: 2rem;
                border-radius: 8px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.12);
            }
            h1 { 
                color: #2c5282; 
                border-bottom: 2px solid #2c5282; 
                padding-bottom: 0.5rem;
                margin-top: 0;
            }
            h2 { 
                color: #2d3748; 
                margin-top: 2rem;
                display: flex;
                align-items: center;
                gap: 0.5rem;
            }
            h2 .icon {
                font-size: 1.2em;
            }
            ul { 
                padding-left: 1.5rem;
                list-style-type: none;
            }
            li {
                margin: 0.5rem 0;
                padding: 0.5rem;
                border-radius: 4px;
            }
            li:hover {
                background: #f0f7ff;
            }
            pre {
                background: #1a202c;
                color: #e2e8f0;
                padding: 1rem;
                border-radius: 4px;
                overflow-x: auto;
                margin: 1rem 0;
            }
            .endpoint { 
                color: #2b6cb0;
                font-family: monaco, consolas, monospace;
                padding: 0.2rem 0.4rem;
                background: #edf2f7;
                border-radius: 3px;
            }
            .method {
                display: inline-block;
                min-width: 60px;
                padding: 0.1rem 0.4rem;
                border-radius: 3px;
                font-size: 0.9em;
                font-weight: bold;
            }
            .get { background: #c6f6d5; color: #276749; }
            .post { background: #bee3f8; color: #2c5282; }
            a { color: #3182ce; text-decoration: none; }
            a:hover { text-decoration: underline; }
            .description {
                color: #4a5568;
                margin-left: 0.5rem;
            }
        </style>
    </head>
    <body>
    <div class="container">
    <h1>Evaluating Academic Potential (EAP) Project</h1>
    
    <h2><span class="icon">🤖</span> Machine Learning API</h2>
    <ul>
        <li>
            <span class="method post">POST</span>
            <span class="endpoint">/api/eap/train/</span>
            <span class="description">Train the ML model (demo with synthetic data)</span>
        </li>
        <li>
            <span class="method post">POST</span>
            <span class="endpoint">/api/eap/predict/</span>
            <span class="description">Get predictions for academic potential</span>
        </li>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/api/eap/status/</span>
            <span class="description">Check if model exists and is ready</span>
        </li>
    </ul>
    <p>Example prediction request (6 features):</p>
    <pre>curl -X POST http://127.0.0.1:8000/api/eap/predict/ \\
    -H "Content-Type: application/json" \\
    -d '{"features": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]}'</pre>
    
    <h2><span class="icon">🍪</span> Cookie Demo Endpoints</h2>
    <ul>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/setcookie/</span>
            <span class="description">Set a demo cookie</span>
        </li>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/getcookie/</span>
            <span class="description">View current cookie value</span>
        </li>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/delcookie/</span>
            <span class="description">Delete the cookie</span>
        </li>
    </ul>
    
    <h2><span class="icon">📝</span> Session Demo Endpoints</h2>
    <ul>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/setsession/</span>
            <span class="description">Create a session</span>
        </li>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/getsession/</span>
            <span class="description">View session data</span>
        </li>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/delsession/</span>
            <span class="description">Delete specific session key</span>
        </li>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/popsession/</span>
            <span class="description">Pop (get and remove) session key</span>
        </li>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/clearsession/</span>
            <span class="description">Clear all session data</span>
        </li>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint">/flushsession/</span>
            <span class="description">Completely remove session</span>
        </li>
    </ul>
    
    <h2><span class="icon">⚙️</span> Admin</h2>
    <ul>
        <li>
            <span class="method get">GET</span>
            <span class="endpoint"><a href="/admin/">/admin/</a></span>
            <span class="description">Django admin interface</span>
        </li>
    </ul>
    </div>
    </body>
    </html>
    """, content_type='text/html; charset=utf-8')

# Create your views here.
def setCookie(request):
   response=HttpResponse("Try to set cookie")
   response.set_cookie("mycookie","1245")
   #response.set_cookie("user","user")
   return response

def getcookie(request):
   cookieval=(request.COOKIES.get('mycookie','guest'))
   #cookieval=(request.COOKIES.get('user'))
   return render(request,'jangoapp/forcookie.html',{"cookieval":cookieval})

def delCookie(request):
   response=HttpResponse("cookie will delete")
   #response.set_cookie('newcookie','124',max_age=10,secure=True)
   response.delete_cookie('mycookie')
   return response

def setSession(request):
    request.session['user_id'] = '123456'
    return HttpResponse( 'session created')

def getSession(request):
    user_id = request.session.get('user_id')
    return HttpResponse(f'User ID: {user_id}')

def delSession(request):
   if 'user_id' in request.session:
      del request.session['user_id']
   return HttpResponse("User id DELETED")

def popSession(request):
   userId=request.session.pop('user_id',"Default",00000)
   return HttpResponse(f'Removed session={userId}')

def clearSession(request):
   request.session.clear()
   return HttpResponse("Session cleared")

def flushSession(request):
   request.session.flush()
   return HttpResponse("session Flushed")