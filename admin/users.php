<?php 
include '../includes/auth.php'; 
include '../includes/db.php'; 

// Security Check: Block non-admins
if ($_SESSION['role'] !== 'admin') {
    header("Location: ../dashboard.php");
    exit();
}

// Handle Delete Request
if (isset($_GET['delete_id'])) {
    $delete_id = (int)$_GET['delete_id'];
    // Prevent admin from deleting themselves
    if ($delete_id !== $_SESSION['user_id']) {
        mysqli_query($conn, "DELETE FROM users WHERE id = $delete_id");
        header("Location: users.php?msg=deleted");
        exit();
    } else {
        header("Location: users.php?error=self_delete");
        exit();
    }
}

include '../includes/header.php'; 

// Fetch all regular users
$result = mysqli_query($conn, "SELECT id, name, email, role, created_at FROM users ORDER BY id DESC");
?>

<div style="display: flex; justify-content: space-between; align-items: center;">
    <h2>Manage Users</h2>
    <a href="dashboard.php" style="text-decoration: none; color: #6c63ff; font-weight: bold;">← Admin Dashboard</a>
</div>

<?php if (isset($_GET['msg']) && $_GET['msg'] == 'deleted'): ?>
    <p style="color: green; font-weight: bold;">User account successfully removed.</p>
<?php endif; ?>

<?php if (isset($_GET['error']) && $_GET['error'] == 'self_delete'): ?>
    <p style="color: red; font-weight: bold;">⚠️ You cannot delete your own admin account!</p>
<?php endif; ?>

<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Email</th>
            <th>Role</th>
            <th>Joined On</th>
            <th>Action</th>
        </tr>
    </thead>
    <tbody>
        <?php while($row = mysqli_fetch_assoc($result)): ?>
        <tr>
            <td><?= $row['id']; ?></td>
            <td><?= htmlspecialchars($row['name']); ?></td>
            <td><?= htmlspecialchars($row['email']); ?></td>
            <td>
                <span style="padding: 3px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; 
                             background: <?= $row['role'] === 'admin' ? '#ffeaa7' : '#dfe6e9'; ?>;">
                    <?= strtoupper($row['role']); ?>
                </span>
            </td>
            <td><?= date('M d, Y', strtotime($row['created_at'])); ?></td>
            <td>
                <?php if ($row['id'] !== $_SESSION['user_id']): ?>
                    <a href="users.php?delete_id=<?= $row['id']; ?>" 
                       onclick="return confirm('Are you absolutely sure you want to delete this user? All their mood entries will be wiped.');" 
                       style="color: #d63031; text-decoration: none; font-weight: bold;">Delete</a>
                <?php else: ?>
                    <span style="color: #b2bec3;">N/A</span>
                <?php endif; ?>
            </td>
        </tr>
        <?php endwhile; ?>
    </tbody>
</table>

<?php include '../includes/footer.php'; ?>