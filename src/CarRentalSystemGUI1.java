import java.awt.*;
import java.sql.*;
import javax.swing.*;
import javax.swing.table.DefaultTableModel;

public class CarRentalSystemGUI1 extends JFrame {

    private static final String[] INDIAN_STATE_CODES = {
            "AP", "AR", "AS", "BR", "CG", "GA", "GJ", "HR", "HP", "JH", "KA", "KL", "MP",
            "MH", "MN", "ML", "MZ", "NL", "OD", "PB", "RJ", "SK", "TN", "TS", "TR", "UP",
            "UK", "WB", "AN", "CH", "DD", "DL", "JK", "LA", "LD", "PY"
    };

    private JTextField aadhaarField;
    private JTextField panField;
    private JTextField licenseField;

    // Database credentials
    private static final String DB_URL = "jdbc:mysql://localhost:3306/car_rental_system";
    private static final String USER = "root"; // Change to your database username
    private static final String PASSWORD = "dbms"; // Change to your database password

    public CarRentalSystemGUI1() {
        setTitle("Car Rental System");
        setSize(600, 400);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLayout(new BorderLayout());

        // Create a custom panel with background image
        BackgroundPanel backgroundPanel = new BackgroundPanel();
        backgroundPanel.setLayout(new GridBagLayout());
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.fill = GridBagConstraints.HORIZONTAL;
        gbc.insets = new Insets(10, 10, 10, 10); // Padding

        // Aadhaar Field
        gbc.gridx = 0;
        gbc.gridy = 0;
        backgroundPanel.add(createLabel("Aadhaar Number (12 digits):"), gbc);
        aadhaarField = new JTextField(15);
        gbc.gridx = 1;
        backgroundPanel.add(aadhaarField, gbc);

        // PAN Field
        gbc.gridx = 0;
        gbc.gridy = 1;
        backgroundPanel.add(createLabel("PAN Number (10 characters):"), gbc);
        panField = new JTextField(15);
        gbc.gridx = 1;
        backgroundPanel.add(panField, gbc);

        // Driving License Field
        gbc.gridx = 0;
        gbc.gridy = 2;
        backgroundPanel.add(createLabel("Driving License (15 characters):"), gbc);
        licenseField = new JTextField(15);
        gbc.gridx = 1;
        backgroundPanel.add(licenseField, gbc);

        // Submit Button
        gbc.gridx = 0;
        gbc.gridy = 3;
        gbc.gridwidth = 2; // Span across both columns
        JButton submitButton = new JButton("Submit");
        backgroundPanel.add(submitButton, gbc);

        // View Rentals Button
        JButton viewRentalsButton = new JButton("View Rentals");
        gbc.gridy = 4;
        backgroundPanel.add(viewRentalsButton, gbc);

        // Action listener for the submit button
        submitButton.addActionListener(e -> handleSubmit());

        // Action listener for the view rentals button
        viewRentalsButton.addActionListener(e -> showRentalData());

        // Add background panel to frame
        add(backgroundPanel, BorderLayout.CENTER);

        // Create database and table
        createDatabaseAndTable();
    }

    private JLabel createLabel(String text) {
        JLabel label = new JLabel(text);
        label.setHorizontalAlignment(JLabel.RIGHT); // Right-align label
        label.setForeground(Color.BLACK); // Change the label color to black
        return label;
    }

    private void createDatabaseAndTable() {
        try (Connection conn = DriverManager.getConnection(DB_URL, USER, PASSWORD);
             Statement stmt = conn.createStatement()) {

            // Create rentals table if it doesn't exist
            String createTableSQL = "CREATE TABLE IF NOT EXISTS rentals (" +
                    "id INT AUTO_INCREMENT PRIMARY KEY," +
                    "aadhaar VARCHAR(12) NOT NULL," +
                    "pan VARCHAR(10) NOT NULL," +
                    "license VARCHAR(15) NOT NULL," +
                    "car_choice VARCHAR(255) NOT NULL," +
                    "rental_type VARCHAR(10) NOT NULL," +
                    "duration INT NOT NULL," +
                    "amount INT NOT NULL," +
                    "payment_method VARCHAR(50) NOT NULL," +  // New column for payment method
                    "payment_status VARCHAR(50) NOT NULL)";
            stmt.executeUpdate(createTableSQL);
        } catch (SQLException e) {
            JOptionPane.showMessageDialog(this, "Error creating database or table: " + e.getMessage(), "Error", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void handleSubmit() {
        String aadhaar = aadhaarField.getText();
        String pan = panField.getText();
        String license = licenseField.getText();

        // Validate Aadhaar
        if (!validateAadhaar(aadhaar)) {
            JOptionPane.showMessageDialog(this, "Error: Invalid Aadhaar number. It should contain exactly 12 digits.",
                    "Error", JOptionPane.ERROR_MESSAGE);
            return;
        }

        // Validate PAN
        if (!validatePAN(pan)) {
            JOptionPane.showMessageDialog(this,
                    "Error: Invalid PAN number. It should consist of 10 characters (5 letters, 4 digits, 1 letter).",
                    "Error", JOptionPane.ERROR_MESSAGE);
            return;
        }

        // Validate Driving License
        if (!validateDrivingLicense(license)) {
            JOptionPane.showMessageDialog(this,
                    "Error: Invalid Driving License. It should start with 2 valid state code letters followed by 13 digits.",
                    "Error", JOptionPane.ERROR_MESSAGE);
            return;
        }

        // Show car menu if all details are valid
        showCarMenu(aadhaar, pan, license);
    }

    private boolean validateAadhaar(String aadhaar) {
        return aadhaar.matches("\\d{12}");
    }

    private boolean validatePAN(String pan) {
        return pan.matches("[A-Z]{5}\\d{4}[A-Z]");
    }

    private boolean validateDrivingLicense(String license) {
        if (!license.matches("[A-Z]{2}\\d{13}")) {
            return false;
        }

        String stateCode = license.substring(0, 2);
        for (String code : INDIAN_STATE_CODES) {
            if (code.equals(stateCode)) {
                return true;
            }
        }
        return false;
    }

    private void showCarMenu(String aadhaar, String pan, String license) {
        String[] categories = {"Standard Cars", "Wedding Cars", "Cars for Trips"};
        int categoryChoice = JOptionPane.showOptionDialog(this,
                "Select a car category:",
                "Car Category Selection",
                JOptionPane.DEFAULT_OPTION,
                JOptionPane.PLAIN_MESSAGE,
                null,
                categories,
                categories[0]);

        if (categoryChoice == -1) {
            return; // No selection, exit
        }

        String[] cars;
        if (categoryChoice == 0) { // Standard Cars
            cars = new String[]{
                    "1. Maruti Swift - ₹400 per hour\n   ₹3000 per day",
                    "2. Hyundai i20 - ₹500 per hour\n   ₹4000 per day",
                    "3. Tata Nexon - ₹500 per hour\n   ₹5000 per day",
                    "4. Toyota Innova - ₹500 per hour\n   ₹5000 per day",
                    "5. Mahindra Thar - ₹500 per hour\n   ₹6000 per day"
            };
        } else if (categoryChoice == 1) { // Wedding Cars
            cars = new String[]{
                    "1. Mercedes-Benz E-Class - ₹2000 per hour\n   ₹15000 per day",
                    "2. BMW 7 Series - ₹2500 per hour\n   ₹18000 per day",
                    "3. Audi A8 - ₹3000 per hour\n   ₹20000 per day",
                    "4. Jaguar XJ - ₹3500 per hour\n   ₹25000 per day",
                    "5. Bentley Continental - ₹4000 per hour\n   ₹30000 per day"
            };
        } else { // Cars for Trips
            cars = new String[]{
                    "1. Mahindra XUV500 - ₹1000 per hour\n   ₹8000 per day",
                    "2. Toyota Fortuner - ₹1200 per hour\n   ₹9000 per day",
                    "3. Tata Safari - ₹1100 per hour\n   ₹8500 per day",
                    "4. Hyundai Creta - ₹900 per hour\n   ₹7000 per day",
                    "5. Kia Seltos - ₹950 per hour\n   ₹7500 per day"
            };
        }

        String carChoice = (String) JOptionPane.showInputDialog(this,
                "Available cars for rental:\n" + String.join("\n", cars) +
                        "\n\nSelect a car by entering the number (1-5):",
                "Car Selection",
                JOptionPane.PLAIN_MESSAGE,
                null,
                null,
                null);

        if (carChoice != null && !carChoice.isEmpty()) {
            try {
                int choice = Integer.parseInt(carChoice);
                if (choice >= 1 && choice <= 5) {
                    showDurationSelection(cars[choice - 1], aadhaar, pan, license, categoryChoice);
                } else {
                    JOptionPane.showMessageDialog(this, "Invalid choice. Please enter a number between 1 and 5.",
                            "Error", JOptionPane.ERROR_MESSAGE);
                }
            } catch (NumberFormatException e) {
                JOptionPane.showMessageDialog(this, "Invalid input. Please enter a number between 1 and 5.",
                        "Error", JOptionPane.ERROR_MESSAGE);
            }
        }
    }

    private void showDurationSelection(String carDetails, String aadhaar, String pan, String license, int categoryChoice) {
        String[] options = {"Hourly", "Daily"};
        int choice = JOptionPane.showOptionDialog(this,
                "You selected: " + carDetails + "\n\nSelect rental duration:",
                "Select Duration",
                JOptionPane.DEFAULT_OPTION,
                JOptionPane.PLAIN_MESSAGE,
                null,
                options,
                options[0]);

        int hourlyRate = 0;
        int dailyRate = 0;

        // Set rates based on car choice and category
        if (categoryChoice == 0) { // Standard Cars
            if (carDetails.contains("Maruti Swift")) {
                hourlyRate = 400;
                dailyRate = 3000;
            } else if (carDetails.contains("Hyundai i20")) {
                hourlyRate = 500;
                dailyRate = 4000;
            } else if (carDetails.contains("Tata Nexon")) {
                hourlyRate = 500;
                dailyRate = 5000;
            } else if (carDetails.contains("Toyota Innova")) {
                hourlyRate = 500;
                dailyRate = 5000;
            } else if (carDetails.contains("Mahindra Thar")) {
                hourlyRate = 500;
                dailyRate = 6000;
            }
        } else if (categoryChoice == 1) { // Wedding Cars
            if (carDetails.contains("Mercedes-Benz E-Class")) {
                hourlyRate = 2000;
                dailyRate = 15000;
            } else if (carDetails.contains("BMW 7 Series")) {
                hourlyRate = 2500;
                dailyRate = 18000;
            } else if (carDetails.contains("Audi A8")) {
                hourlyRate = 3000;
                dailyRate = 20000;
            } else if (carDetails.contains("Jaguar XJ")) {
                hourlyRate = 3500;
                dailyRate = 25000;
            } else if (carDetails.contains("Bentley Continental")) {
                hourlyRate = 4000;
                dailyRate = 30000;
            }
        } else if (categoryChoice == 2) { // Cars for Trips
            if (carDetails.contains("Mahindra XUV500")) {
                hourlyRate = 1000;
                dailyRate = 8000;
            } else if (carDetails.contains("Toyota Fortuner")) {
                hourlyRate = 1200;
                dailyRate = 9000;
            } else if (carDetails.contains("Tata Safari")) {
                hourlyRate = 1100;
                dailyRate = 8500;
            } else if (carDetails.contains("Hyundai Creta")) {
                hourlyRate = 900;
                dailyRate = 7000;
            } else if (carDetails.contains("Kia Seltos")) {
                hourlyRate = 950;
                dailyRate = 7500;
            }
        }

        int amount;
        String rentalType;
        int duration = 0;
        try {
            if (choice == 0) { // Hourly
                duration = Integer.parseInt(JOptionPane.showInputDialog(this, "Enter hours:"));
                amount = hourlyRate * duration;
                rentalType = "Hourly";
            } else { // Daily
                duration = Integer.parseInt(JOptionPane.showInputDialog(this, "Enter days:"));
                amount = dailyRate * duration;
                rentalType = "Daily";
            }

            String paymentMethod = selectPaymentMethod();

            if (showPaymentDialog(amount, paymentMethod)) { // If payment is successful
                storeRentalData(aadhaar, pan, license, carDetails, rentalType, duration, amount, paymentMethod, "Paid");
            } else {
                storeRentalData(aadhaar, pan, license, carDetails, rentalType, duration, amount, paymentMethod, "Not Paid");
            }
        } catch (NumberFormatException e) {
            JOptionPane.showMessageDialog(this, "Invalid input. Please enter a valid number.", "Error",
                    JOptionPane.ERROR_MESSAGE);
        }
    }

    private String selectPaymentMethod() {
        String[] paymentOptions = {"Credit Card", "Debit Card", "UPI", "Net Banking", "Cash"};
        String paymentMethod = (String) JOptionPane.showInputDialog(this,
                "Select payment method:",
                "Payment Method Selection",
                JOptionPane.QUESTION_MESSAGE,
                null,
                paymentOptions,
                paymentOptions[0]);

        return paymentMethod != null ? paymentMethod : "Cash"; // Default to "Cash" if null
    }

    private boolean showPaymentDialog(int amount, String paymentMethod) {
        int response = JOptionPane.showConfirmDialog(this,
                "Total Amount: ₹" + amount + "\nPayment Method: " + paymentMethod + "\nDo you wish to proceed with the payment?",
                "Payment Confirmation",
                JOptionPane.YES_NO_OPTION,
                JOptionPane.QUESTION_MESSAGE);

        return response == JOptionPane.YES_OPTION;
    }

    private void storeRentalData(String aadhaar, String pan, String license, String carChoice, String rentalType, int duration, int amount, String paymentMethod, String paymentStatus) {
        try (Connection conn = DriverManager.getConnection(DB_URL, USER, PASSWORD);
             PreparedStatement pstmt = conn.prepareStatement("INSERT INTO rentals (aadhaar, pan, license, car_choice, rental_type, duration, amount, payment_method, payment_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)")) {
            pstmt.setString(1, aadhaar);
            pstmt.setString(2, pan);
            pstmt.setString(3, license);
            pstmt.setString(4, carChoice);
            pstmt.setString(5, rentalType);
            pstmt.setInt(6, duration);
            pstmt.setInt(7, amount);
            pstmt.setString(8, paymentMethod);
            pstmt.setString(9, paymentStatus);
            pstmt.executeUpdate();
            JOptionPane.showMessageDialog(this, "Rental details saved successfully.");
        } catch (SQLException e) {
            JOptionPane.showMessageDialog(this, "Error saving rental details: " + e.getMessage(), "Error", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void showRentalData() {
        DefaultTableModel model = new DefaultTableModel();
        model.addColumn("Aadhaar");
        model.addColumn("PAN");
        model.addColumn("License");
        model.addColumn("Car Choice");
        model.addColumn("Rental Type");
        model.addColumn("Duration");
        model.addColumn("Amount");
        model.addColumn("Payment Method");
        model.addColumn("Payment Status");

        try (Connection conn = DriverManager.getConnection(DB_URL, USER, PASSWORD);
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery("SELECT * FROM rentals")) {
            while (rs.next()) {
                model.addRow(new Object[]{
                        rs.getString("aadhaar"),
                        rs.getString("pan"),
                        rs.getString("license"),
                        rs.getString("car_choice"),
                        rs.getString("rental_type"),
                        rs.getInt("duration"),
                        rs.getInt("amount"),
                        rs.getString("payment_method"),
                        rs.getString("payment_status")
                });
            }
        } catch (SQLException e) {
            JOptionPane.showMessageDialog(this, "Error retrieving rental data: " + e.getMessage(), "Error", JOptionPane.ERROR_MESSAGE);
        }

        JTable table = new JTable(model);
        JScrollPane scrollPane = new JScrollPane(table);
        scrollPane.setPreferredSize(new Dimension(800, 300));
        JOptionPane.showMessageDialog(this, scrollPane, "Rental Data", JOptionPane.PLAIN_MESSAGE);
    }

    private static class BackgroundPanel extends JPanel {
        @Override
        protected void paintComponent(Graphics g) {
            super.paintComponent(g);
            g.setColor(Color.LIGHT_GRAY);
            g.fillRect(0, 0, getWidth(), getHeight());
        }
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            CarRentalSystemGUI1 gui = new CarRentalSystemGUI1();
            gui.setVisible(true);
        });
    }
}
