# Machine Learning Basics: Lecture Notes

## What is machine learning?

Machine learning is a field of computer science in which systems learn patterns from data instead of following hand-written rules. Arthur Samuel, who built a checkers program that improved by playing against itself, described it in 1959 as giving computers the ability to learn without being explicitly programmed.

There are three main types. In supervised learning the model learns from labelled examples, where every input comes with the correct output. In unsupervised learning the data has no labels and the model looks for structure, such as groups of similar items. In reinforcement learning an agent learns by taking actions in an environment and receiving rewards or penalties.

## Supervised learning: regression and classification

Supervised problems come in two kinds. Regression predicts a continuous number, such as a house price or tomorrow's temperature. Classification predicts a category, such as whether an email is spam or not spam.

Linear regression fits a straight line (or a flat surface in more dimensions) to the data by finding weights that minimise the mean squared error, the average of the squared differences between predicted and true values. Despite its name, logistic regression is a classification method: it passes a weighted sum of the inputs through the sigmoid function to produce a probability between 0 and 1.

Decision trees split the data with a series of yes-or-no questions about the features. A random forest trains many decision trees on random samples of the data and random subsets of the features, then combines their votes. This averaging reduces overfitting compared with a single tree.

## Unsupervised learning

K-means clustering groups data into k clusters. It starts with k randomly placed centres, assigns each point to its nearest centre, moves each centre to the mean of its assigned points, and repeats until the assignments stop changing. The number k must be chosen in advance, often with the elbow method.

Principal component analysis (PCA) reduces the number of features by finding new axes, called principal components, that capture the most variance in the data. It is often used to visualise high-dimensional data in two or three dimensions.

## Training, validation and test sets

Data is usually split into three parts. The training set is used to fit the model's parameters. The validation set is used to tune hyperparameters, such as the depth of a tree or the learning rate, and to choose between models. The test set is used only once at the end to estimate how the model will perform on new, unseen data. A common split is 70 percent training, 15 percent validation and 15 percent test. Cross-validation, such as k-fold cross-validation, rotates which part of the data is used for validation so that every example is used for both training and validation.

## Overfitting and underfitting

A model overfits when it learns the training data too closely, including its noise, so it performs well on training data but poorly on new data. A model underfits when it is too simple to capture the real pattern, so it performs poorly on both. This is described as the bias-variance trade-off: simple models have high bias, while very flexible models have high variance.

Ways to reduce overfitting include collecting more data, using a simpler model, regularisation, and early stopping. L1 regularisation (lasso) adds the sum of the absolute values of the weights to the loss and can push some weights to exactly zero, which acts as feature selection. L2 regularisation (ridge) adds the sum of the squared weights and shrinks all weights towards zero without removing them. In neural networks, dropout randomly switches off a fraction of neurons during training.

## Gradient descent

Most models are trained with gradient descent. The algorithm computes the gradient of the loss with respect to each weight and moves the weights a small step in the opposite direction of the gradient. The size of that step is the learning rate. If the learning rate is too large the loss can bounce around or diverge; if it is too small training is very slow. Stochastic gradient descent updates the weights using one example or a small mini-batch at a time, which is faster and adds noise that can help escape poor solutions.

## Evaluating classifiers

Accuracy is the share of predictions that are correct, but it can be misleading when classes are imbalanced. If only 1 percent of transactions are fraud, a model that always predicts "not fraud" is 99 percent accurate but useless.

Precision is the share of predicted positives that are truly positive: true positives divided by (true positives plus false positives). Recall is the share of real positives that the model finds: true positives divided by (true positives plus false negatives). The F1 score is the harmonic mean of precision and recall. A confusion matrix shows true positives, false positives, true negatives and false negatives in a table. The ROC curve plots the true positive rate against the false positive rate at different thresholds, and the area under it (AUC) summarises performance in one number, where 0.5 means random guessing and 1.0 means perfect.
