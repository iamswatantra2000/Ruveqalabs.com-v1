import { Children, isValidElement, type ReactElement, type ReactNode } from "react";

import { QuizCard, type QuizQuestion } from "./quiz-card";

/** <Quiz id> / <Question prompt why> / <Option correct> (Docs/Quiz card 71:1368).
 *  Server wrapper: reads the questions out of the MDX children and hands plain data (options stay
 *  rendered MDX) to the client card. Question and Option are markers; they render nothing alone. */
type QuestionProps = { prompt: string; why?: string; children?: ReactNode };
type OptionProps = { correct?: boolean; children?: ReactNode };

/** Marker: read by the parent, renders nothing itself. */
export const Question: (props: QuestionProps) => ReactNode = () => null;

/** Marker: read by the parent, renders nothing itself. */
export const Option: (props: OptionProps) => ReactNode = () => null;

function elementsOf<P>(children: ReactNode, type: (p: P) => ReactNode): ReactElement<P>[] {
  return Children.toArray(children).filter(
    (c): c is ReactElement<P> => isValidElement(c) && c.type === type,
  );
}

export function Quiz({ id, children }: { id: string; children?: ReactNode }) {
  const questions: QuizQuestion[] = elementsOf<QuestionProps>(children, Question).map((q) => ({
    prompt: q.props.prompt,
    why: q.props.why,
    options: elementsOf<OptionProps>(q.props.children, Option).map((o) => ({
      label: o.props.children,
      correct: Boolean(o.props.correct),
    })),
  }));
  return <QuizCard id={id} questions={questions} />;
}
