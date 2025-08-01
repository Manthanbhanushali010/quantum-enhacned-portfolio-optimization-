# Quantum Portfolio Optimizer

A cutting-edge Next.js 14 application that demonstrates quantum-enhanced portfolio optimization with real-time dashboard, interactive controls, and beautiful quantum-inspired UI.

## 🚀 Features

### Core Functionality
- **Real-time Quantum Status Dashboard** - Monitor qubits, coherence, gate fidelity, and system temperature
- **Interactive Optimization Controls** - Adjust risk tolerance, target returns, ESG weights, and more
- **Portfolio Allocation Display** - View asset allocations with quantum scores and Sharpe ratios
- **Quantum Circuit Visualization** - Interactive circuit diagram with step-by-step execution
- **Progress Tracking** - Real-time optimization progress with animated states
- **Metrics Dashboard** - Comprehensive portfolio metrics with charts and analytics

### Technical Features
- **Next.js 14** with App Router and TypeScript
- **Real-time WebSocket Integration** for live updates
- **Responsive Design** optimized for desktop and tablet
- **Dark Theme** with quantum-inspired gradients
- **Framer Motion** animations and transitions
- **Recharts** for data visualization
- **Tailwind CSS** with custom quantum-themed components
- **Modern React Patterns** including hooks, context, and suspense

## 🛠️ Tech Stack

- **Framework**: Next.js 14
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Animations**: Framer Motion
- **Charts**: Recharts
- **Icons**: Lucide React
- **Real-time**: WebSocket (simulated)
- **State Management**: React Context

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd quantum-portfolio-optimizer
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Run the development server**
   ```bash
   npm run dev
   ```

4. **Open your browser**
   Navigate to [http://localhost:3000](http://localhost:3000)

## 🎯 Usage

### Dashboard Overview
The main dashboard provides a comprehensive view of all system components:
- **Quantum Status**: Real-time quantum computing metrics
- **Optimization Controls**: Interactive sliders for portfolio parameters
- **Portfolio Metrics**: Key performance indicators and charts
- **Portfolio Allocation**: Asset breakdown with sorting capabilities
- **Progress Tracker**: Optimization progress with step-by-step updates

### Navigation
Use the tab navigation to focus on specific components:
- **Dashboard**: Complete overview
- **Quantum Status**: Quantum computing metrics
- **Controls**: Optimization parameters
- **Portfolio**: Asset allocation and performance
- **Circuit**: Quantum circuit visualization
- **Progress**: Optimization progress tracking

### Interactive Features
- **Real-time Updates**: All metrics update automatically
- **Sortable Portfolio**: Click column headers to sort assets
- **Interactive Circuit**: Play/pause/step through quantum circuit
- **Responsive Controls**: Adjust optimization parameters in real-time
- **Animated Transitions**: Smooth animations throughout the interface

## 🏗️ Project Structure

```
src/
├── app/                    # Next.js App Router
│   ├── globals.css        # Global styles and quantum themes
│   ├── layout.tsx         # Root layout with WebSocket provider
│   └── page.tsx           # Main dashboard page
├── components/            # React components
│   ├── QuantumStatus.tsx  # Quantum computing status dashboard
│   ├── OptimizationControls.tsx  # Interactive controls
│   ├── PortfolioAllocation.tsx   # Portfolio display
│   ├── QuantumCircuit.tsx        # Circuit visualization
│   ├── ProgressTracker.tsx       # Progress tracking
│   └── MetricsDisplay.tsx        # Metrics and charts
├── context/               # React context
│   └── WebSocketContext.tsx      # WebSocket state management
├── types/                 # TypeScript type definitions
│   └── index.ts           # Application types
└── lib/                   # Utility functions
```

## 🎨 Design System

### Color Palette
- **Primary**: Blue gradients (#3b82f6 to #8b5cf6)
- **Secondary**: Purple gradients (#8b5cf6 to #ec4899)
- **Success**: Green (#10b981)
- **Warning**: Yellow (#f59e0b)
- **Error**: Red (#ef4444)
- **Background**: Dark grays (#111827 to #1f2937)

### Quantum-Inspired Elements
- **Gradient Backgrounds**: Animated quantum particle effects
- **Glass Morphism**: Translucent panels with backdrop blur
- **Glow Effects**: Subtle quantum-inspired glows
- **Animated Particles**: Floating quantum particles
- **Circuit Visualizations**: Interactive quantum gate diagrams

## 🔧 Configuration

### Environment Variables
Create a `.env.local` file for environment-specific settings:
```env
NEXT_PUBLIC_WEBSOCKET_URL=ws://localhost:8080
NEXT_PUBLIC_API_URL=http://localhost:3001
```

### Customization
- **Themes**: Modify `globals.css` for custom quantum themes
- **Components**: Each component is modular and customizable
- **Data**: Replace mock data with real API endpoints
- **WebSocket**: Implement real WebSocket server for live updates

## 📊 Data Flow

1. **WebSocket Context**: Manages real-time state updates
2. **Component Updates**: Components subscribe to context changes
3. **User Interactions**: Controls send messages via WebSocket
4. **Real-time Updates**: Server pushes updates to all connected clients
5. **Visual Feedback**: Animations and transitions provide user feedback

## 🚀 Deployment

### Vercel (Recommended)
1. Connect your GitHub repository to Vercel
2. Configure environment variables
3. Deploy automatically on push to main branch

### Other Platforms
```bash
# Build the application
npm run build

# Start production server
npm start
```

## 🔮 Future Enhancements

- **Real Quantum Backend**: Integration with actual quantum computing APIs
- **Advanced Analytics**: Machine learning insights and predictions
- **Multi-Portfolio Support**: Manage multiple portfolios simultaneously
- **Historical Data**: Backtesting and historical performance analysis
- **Mobile App**: React Native companion application
- **API Documentation**: Comprehensive API documentation
- **Testing Suite**: Unit and integration tests

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Next.js Team** for the amazing framework
- **Tailwind CSS** for the utility-first CSS framework
- **Framer Motion** for smooth animations
- **Recharts** for beautiful data visualizations
- **Lucide** for the comprehensive icon set

## 📞 Support

For support and questions:
- Create an issue in the GitHub repository
- Contact the development team
- Check the documentation

---

**Built with ❤️ and quantum computing principles**

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd quantum-portfolio-optimizer
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Run the development server**
   ```bash
   npm run dev
   ```

4. **Open your browser**
   Navigate to [http://localhost:3000](http://localhost:3000)

## 🎯 Usage

### Dashboard Overview
The main dashboard provides a comprehensive view of all system components:
- **Quantum Status**: Real-time quantum computing metrics
- **Optimization Controls**: Interactive sliders for portfolio parameters
- **Portfolio Metrics**: Key performance indicators and charts
- **Portfolio Allocation**: Asset breakdown with sorting capabilities
- **Progress Tracker**: Optimization progress with step-by-step updates

### Navigation
Use the tab navigation to focus on specific components:
- **Dashboard**: Complete overview
- **Quantum Status**: Quantum computing metrics
- **Controls**: Optimization parameters
- **Portfolio**: Asset allocation and performance
- **Circuit**: Quantum circuit visualization
- **Progress**: Optimization progress tracking

### Interactive Features
- **Real-time Updates**: All metrics update automatically
- **Sortable Portfolio**: Click column headers to sort assets
- **Interactive Circuit**: Play/pause/step through quantum circuit
- **Responsive Controls**: Adjust optimization parameters in real-time
- **Animated Transitions**: Smooth animations throughout the interface

## 🏗️ Project Structure

```
src/
├── app/                    # Next.js App Router
│   ├── globals.css        # Global styles and quantum themes
│   ├── layout.tsx         # Root layout with WebSocket provider
│   └── page.tsx           # Main dashboard page
├── components/            # React components
│   ├── QuantumStatus.tsx  # Quantum computing status dashboard
│   ├── OptimizationControls.tsx  # Interactive controls
│   ├── PortfolioAllocation.tsx   # Portfolio display
│   ├── QuantumCircuit.tsx        # Circuit visualization
│   ├── ProgressTracker.tsx       # Progress tracking
│   └── MetricsDisplay.tsx        # Metrics and charts
├── context/               # React context
│   └── WebSocketContext.tsx      # WebSocket state management
├── types/                 # TypeScript type definitions
│   └── index.ts           # Application types
└── lib/                   # Utility functions
```

## 🎨 Design System

### Color Palette
- **Primary**: Blue gradients (#3b82f6 to #8b5cf6)
- **Secondary**: Purple gradients (#8b5cf6 to #ec4899)
- **Success**: Green (#10b981)
- **Warning**: Yellow (#f59e0b)
- **Error**: Red (#ef4444)
- **Background**: Dark grays (#111827 to #1f2937)

### Quantum-Inspired Elements
- **Gradient Backgrounds**: Animated quantum particle effects
- **Glass Morphism**: Translucent panels with backdrop blur
- **Glow Effects**: Subtle quantum-inspired glows
- **Animated Particles**: Floating quantum particles
- **Circuit Visualizations**: Interactive quantum gate diagrams

## 🔧 Configuration

### Environment Variables
Create a `.env.local` file for environment-specific settings:
```env
NEXT_PUBLIC_WEBSOCKET_URL=ws://localhost:8080
NEXT_PUBLIC_API_URL=http://localhost:3001
```

### Customization
- **Themes**: Modify `globals.css` for custom quantum themes
- **Components**: Each component is modular and customizable
- **Data**: Replace mock data with real API endpoints
- **WebSocket**: Implement real WebSocket server for live updates

## 📊 Data Flow

1. **WebSocket Context**: Manages real-time state updates
2. **Component Updates**: Components subscribe to context changes
3. **User Interactions**: Controls send messages via WebSocket
4. **Real-time Updates**: Server pushes updates to all connected clients
5. **Visual Feedback**: Animations and transitions provide user feedback

## 🚀 Deployment

### Vercel (Recommended)
1. Connect your GitHub repository to Vercel
2. Configure environment variables
3. Deploy automatically on push to main branch

### Other Platforms
```bash
# Build the application
npm run build

# Start production server
npm start
```

## 🔮 Future Enhancements

- **Real Quantum Backend**: Integration with actual quantum computing APIs
- **Advanced Analytics**: Machine learning insights and predictions
- **Multi-Portfolio Support**: Manage multiple portfolios simultaneously
- **Historical Data**: Backtesting and historical performance analysis
- **Mobile App**: React Native companion application
- **API Documentation**: Comprehensive API documentation
- **Testing Suite**: Unit and integration tests

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Next.js Team** for the amazing framework
- **Tailwind CSS** for the utility-first CSS framework
- **Framer Motion** for smooth animations
- **Recharts** for beautiful data visualizations
- **Lucide** for the comprehensive icon set

## 📞 Support

For support and questions:
- Create an issue in the GitHub repository
- Contact the development team
- Check the documentation

---

**Built with ❤️ and quantum computing principles**
