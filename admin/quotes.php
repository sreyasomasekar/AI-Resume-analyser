<?php 
include '../includes/auth.php'; 
include '../includes/db.php'; 

// Security Check: Block non-admins
if ($_SESSION['role'] !== 'admin') {
    header("Location: ../dashboard.php");
    exit();
}

// Handle Add New Quote Request
$msg = "";
if ($_SERVER['REQUEST_METHOD'] == 'POST' && isset($_POST['add_quote'])) {
    $quote_text = mysqli_real_escape_string($conn, $_POST['quote_text']);
    $author     = mysqli_real_escape_string($conn, $_POST['author']);
    
    if (!empty($quote_text)) {
        if (empty($author)) { $author = "Unknown"; }
        $sql = "INSERT INTO quotes (quote_text, author) VALUES (?, ?)";
        $stmt = mysqli_prepare($conn, $sql);
        mysqli_stmt_bind_param($stmt, "ss", $quote_text, $author);
        mysqli_stmt_execute($stmt);
        $msg = "Quote added successfully!";
    }
}

// Handle Delete Quote Request
if (isset($_GET['delete_quote_id'])) {
    $delete_id = (int)$_GET['delete_quote_id'];
    mysqli_query($conn, "DELETE FROM quotes WHERE id = $delete_id");
    header("Location: quotes.php?msg=deleted");
    exit();
}

include '../includes/header.php'; 

// Fetch all quotes
$quotes_result = mysqli_query($conn, "SELECT * FROM quotes ORDER BY id DESC");
?>

<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
    <h2>Manage Motivational Quotes</h2>
    <a href="dashboard.php" style="text-decoration: none; color: #6c63ff; font-weight: bold;">← Admin Dashboard</a>
</div>

<?php if (!empty($msg)): ?><p style="color: green; font-weight: bold;"><?= $msg; ?></p><?php endif; ?>
<?php if (isset($_GET['msg']) && $_GET['msg'] == 'deleted'): ?><p style="color: green; font-weight: bold;">Quote deleted successfully.</p><?php endif; ?>

<!-- Form to Add a New Quote -->
<div style="background: #f8f9fa; padding: 20px; border: 1px solid #dfe6e9; border-radius: 8px; margin-bottom: 40px;">
    <h3>Add a New Quote</h3>
    <form method="POST" action="quotes.php">
        <div class="form-group">
            <label>Quote Text</label>
            <textarea name="quote_text" rows="3" required placeholder="Type something inspiring..."></textarea>
        </div>
        <div class="form-group">
            <label>Author</label>
            <input type="text" name="author" placeholder="e.g., Marcus Aurelius (Leave blank for Unknown)">
        </div>
        <button type="submit" name="add_quote">Save Quote</button>
    </form>
</div>

<!-- List of Existing Quotes -->
<h3>Existing Database Quotes</h3>
<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Quote Text</th>
            <th>Author</th>
            <th>Action</th>
        </tr>
    </thead>
    <tbody>
        <?php while($q = mysqli_fetch_assoc($quotes_result)): ?>
        <tr>
            <td><?= $q['id']; ?></td>
            <td style="font-style: italic;">"<?= htmlspecialchars($q['quote_text']); ?>"</td>
            <td style="font-weight: bold; white-space: nowrap;"><?= htmlspecialchars($q['author']); ?></td>
            <td>
                <a href="quotes.php?delete_quote_id=<?= $q['id']; ?>" 
                   onclick="return confirm('Delete this quote?');" 
                   style="color: #d63031; text-decoration: none; font-weight: bold;">Delete</a>
            </td>
        </tr>
        <?php endwhile; ?>
    </tbody>
</table>

<?php include '../includes/footer.php'; ?>