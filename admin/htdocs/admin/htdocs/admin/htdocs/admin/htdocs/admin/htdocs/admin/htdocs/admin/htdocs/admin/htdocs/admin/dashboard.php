<?php 
include 'includes/auth.php'; 
include 'includes/db.php'; 
include 'includes/header.php'; 

$user_name = isset($_SESSION['user_name']) ? $_SESSION['user_name'] : 'Friend';
?>

<div style="background-color: #f2f5f3; min-height: 100vh; width: 100vw; position: absolute; left: 0; margin-top: 0; padding: 80px 40px; display: flex; flex-direction: column; align-items: center; box-sizing: border-box;">

    <h1 style="font-size: 28px; font-weight: 500; color: #2f3e36; letter-spacing: -0.5px; margin-bottom: 48px; text-align: center;">
        Welcome back, <?php echo htmlspecialchars($user_name); ?>!
    </h1>

    <div style="background: #ffffff; max-width: 900px; width: 100%; border-radius: 20px; padding: 32px 40px; border: 1px solid #e2e8e4; border-left: 6px solid #8fa89b; margin-bottom: 48px; box-shadow: 0 10px 30px rgba(143,168,155,0.04);">
        <p style="font-style: italic; color: #2f3e36; font-size: 16px; line-height: 1.7; margin-bottom: 8px; font-family: Georgia, serif;">
            "It is during our darkest moments that we must focus to see the light."
        </p>
        <span style="font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; color: #7f8c85;">
            — Aristotle
        </span>
    </div>

    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(380px, 1fr)); gap: 40px; max-width: 900px; width: 100%; margin-bottom: 80px; box-sizing: border-box;">
        
        <div style="background: #ffffff; border-radius: 24px; padding: 40px; border: 1px solid #e2e8e4; text-align: center; box-shadow: 0 12px 40px rgba(47,62,54,0.03); display: flex; flex-direction: column; justify-content: space-between; min-height: 260px;">
            <div style="margin-bottom: 24px;">
                <h3 style="font-size: 20px; font-weight: 600; color: #2f3e36; margin-bottom: 12px;">Need to log today?</h3>
                <p style="color: #65756c; font-size: 14.5px; line-height: 1.6;">Keep your entry sequence updated, reflect on recent events, and track your internal flow.</p>
            </div>
            <a href="log_mood.php" style="display: block; background: #8fa89b; color: white; text-decoration: none; padding: 16px 32px; border-radius: 12px; font-size: 15px; font-weight: 500; letter-spacing: 0.3px; transition: background 0.2s ease; box-shadow: 0 4px 12px rgba(143,168,155,0.2);">
                Log Mood Now
            </a>
        </div>

        <div style="background: #ffffff; border-radius: 24px; padding: 40px; border: 1px solid #e2e8e4; text-align: center; box-shadow: 0 12px 40px rgba(47,62,54,0.03); display: flex; flex-direction: column; justify-content: space-between; min-height: 260px;">
            <div style="margin-bottom: 24px;">
                <h3 style="font-size: 20px; font-weight: 600; color: #2f3e36; margin-bottom: 12px;">Review Analytics</h3>
                <p style="color: #65756c; font-size: 14.5px; line-height: 1.6;">Visualize critical mental data metrics, emotional indicators, and trends over time.</p>
            </div>
            <a href="graph.php" style="display: block; background: #2f3e36; color: white; text-decoration: none; padding: 16px 32px; border-radius: 12px; font-size: 15px; font-weight: 500; letter-spacing: 0.3px; transition: background 0.2s ease;">
                View Trends
            </a>
        </div>

    </div>

</div>

<style>
    nav.navbar {
        padding: 24px 80px !important; /* Pulls the nav elements inward from the extreme edges of the browser monitor screen */
    }
    .nav-links a {
        margin-left: 36px !important; /* Gives breathing space between each link menu item */
    }
</style>

<?php include 'includes/footer.php'; ?>